// SPDX-License-Identifier: GPL-2.0-only
/* lab_regs v1: a platform driver for a dedicated teaching IP, Linux 6.12+. */
#include <linux/atomic.h>
#include <linux/bitops.h>
#include <linux/clk.h>
#include <linux/device.h>
#include <linux/err.h>
#include <linux/interrupt.h>
#include <linux/io.h>
#include <linux/ioport.h>
#include <linux/kernel.h>
#include <linux/module.h>
#include <linux/of.h>
#include <linux/platform_device.h>
#include <linux/slab.h>
#include <linux/sysfs.h>

#define LAB_ID_REG       0x00
#define LAB_VERSION      0x04
#define LAB_COUNT        0x08
#define LAB_CONTROL      0x0c
#define LAB_SCRATCH      0x10
#define LAB_IRQ_PENDING  0x14
#define LAB_IRQ_ENABLE   0x18
#define LAB_EXPECTED_ID  0x4c414231U
#define LAB_EVENT        BIT(0)

struct lab_regs {
	void __iomem *base;
	atomic64_t irq_count;
	int irq;
};

/* Bit 0 of IRQ_PENDING is W1C and reads have no side effects in this ABI. */
static void lab_quiesce(struct lab_regs *lab)
{
	writel(0, lab->base + LAB_IRQ_ENABLE);
	writel(LAB_EVENT, lab->base + LAB_IRQ_PENDING);
	readl(lab->base + LAB_IRQ_PENDING);
}

static irqreturn_t lab_irq(int irq, void *cookie)
{
	struct lab_regs *lab = cookie;

	if (!(readl(lab->base + LAB_IRQ_PENDING) & LAB_EVENT))
		return IRQ_NONE;
	writel(LAB_EVENT, lab->base + LAB_IRQ_PENDING);
	readl(lab->base + LAB_IRQ_PENDING);
	atomic64_inc(&lab->irq_count);
	return IRQ_HANDLED;
}

static ssize_t version_show(struct device *dev, struct device_attribute *attr,
			    char *buf)
{
	struct lab_regs *lab = dev_get_drvdata(dev);

	return sysfs_emit(buf, "0x%08x\n", readl(lab->base + LAB_VERSION));
}
static DEVICE_ATTR_RO(version);

static ssize_t hw_count_show(struct device *dev, struct device_attribute *attr,
			     char *buf)
{
	struct lab_regs *lab = dev_get_drvdata(dev);

	return sysfs_emit(buf, "%u\n", readl(lab->base + LAB_COUNT));
}
static DEVICE_ATTR_RO(hw_count);

static ssize_t irq_count_show(struct device *dev, struct device_attribute *attr,
			      char *buf)
{
	struct lab_regs *lab = dev_get_drvdata(dev);

	return sysfs_emit(buf, "%lld\n", (long long)atomic64_read(&lab->irq_count));
}
static DEVICE_ATTR_RO(irq_count);

static ssize_t scratch_show(struct device *dev, struct device_attribute *attr,
			    char *buf)
{
	struct lab_regs *lab = dev_get_drvdata(dev);

	return sysfs_emit(buf, "0x%08x\n", readl(lab->base + LAB_SCRATCH));
}

static ssize_t scratch_store(struct device *dev, struct device_attribute *attr,
			     const char *buf, size_t count)
{
	struct lab_regs *lab = dev_get_drvdata(dev);
	u32 value;
	int err = kstrtou32(buf, 0, &value);

	if (err)
		return err;
	writel(value, lab->base + LAB_SCRATCH);
	return count;
}
static DEVICE_ATTR_RW(scratch);

static ssize_t trigger_store(struct device *dev, struct device_attribute *attr,
			     const char *buf, size_t count)
{
	struct lab_regs *lab = dev_get_drvdata(dev);

	if (!sysfs_streq(buf, "1"))
		return -EINVAL;
	writel(LAB_EVENT, lab->base + LAB_CONTROL);
	return count;
}
static DEVICE_ATTR_WO(trigger);

static struct attribute *lab_attrs[] = {
	&dev_attr_version.attr,
	&dev_attr_hw_count.attr,
	&dev_attr_irq_count.attr,
	&dev_attr_scratch.attr,
	&dev_attr_trigger.attr,
	NULL,
};

static const struct attribute_group lab_group = {
	.name = "lab",
	.attrs = lab_attrs,
};

static int lab_probe(struct platform_device *pdev)
{
	struct device *dev = &pdev->dev;
	struct lab_regs *lab;
	struct resource *res;
	struct clk *clk;
	u32 id;
	int err;

	lab = devm_kzalloc(dev, sizeof(*lab), GFP_KERNEL);
	if (!lab)
		return -ENOMEM;
	res = platform_get_resource(pdev, IORESOURCE_MEM, 0);
	if (!res || !IS_ALIGNED(res->start, sizeof(u32)) ||
	    resource_size(res) < LAB_IRQ_ENABLE + sizeof(u32))
		return dev_err_probe(dev, -EINVAL, "invalid register window\n");
	clk = devm_clk_get_optional_enabled(dev, NULL);
	if (IS_ERR(clk))
		return dev_err_probe(dev, PTR_ERR(clk), "cannot enable bus clock\n");
	lab->base = devm_ioremap_resource(dev, res);
	if (IS_ERR(lab->base))
		return PTR_ERR(lab->base);
	lab->irq = platform_get_irq(pdev, 0);
	if (lab->irq < 0)
		return dev_err_probe(dev, lab->irq, "interrupt is required\n");
	id = readl(lab->base + LAB_ID_REG);
	if (id != LAB_EXPECTED_ID)
		return dev_err_probe(dev, -ENODEV, "unexpected IP ID 0x%08x\n", id);

	lab_quiesce(lab);
	atomic64_set(&lab->irq_count, 0);
	platform_set_drvdata(pdev, lab);
	err = devm_request_irq(dev, lab->irq, lab_irq, 0, dev_name(dev), lab);
	if (err)
		return dev_err_probe(dev, err, "cannot request interrupt\n");
	writel(LAB_EVENT, lab->base + LAB_IRQ_ENABLE);
	err = sysfs_create_group(&dev->kobj, &lab_group);
	if (err) {
		lab_quiesce(lab);
		synchronize_irq(lab->irq);
		return dev_err_probe(dev, err, "cannot create lab attributes\n");
	}
	return 0;
}

static void lab_remove(struct platform_device *pdev)
{
	struct lab_regs *lab = platform_get_drvdata(pdev);

	/* Drain active sysfs callbacks while registers and IRQ are still valid. */
	sysfs_remove_group(&pdev->dev.kobj, &lab_group);
	lab_quiesce(lab);
	synchronize_irq(lab->irq);
	/* devres releases IRQ, mapping, clock and state after remove returns. */
}

static const struct of_device_id lab_of_match[] = {
	{ .compatible = "training,lab-regs-v1" },
	{ }
};
MODULE_DEVICE_TABLE(of, lab_of_match);

static struct platform_driver lab_driver = {
	.probe = lab_probe,
	.remove = lab_remove,
	.driver = {
		.name = "samurai-lab-regs",
		.of_match_table = lab_of_match,
	},
};
module_platform_driver(lab_driver);

MODULE_DESCRIPTION("Register and IRQ demonstration for the lab_regs RTL peripheral");
MODULE_LICENSE("GPL");

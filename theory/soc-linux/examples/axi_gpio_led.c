/* SPDX-License-Identifier: MIT
 * For a dedicated AXI GPIO instance: channel 1, one output bit connected
 * to a lab LED, exclusive ownership, little-endian ARM. Use its exported
 * base from Vivado. In particular, the SDR design's GPIO can drive other nets.
 */
#define _POSIX_C_SOURCE 200809L
#define _FILE_OFFSET_BITS 64
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

#ifndef LAB_GPIO_BASE
#error "Define LAB_GPIO_BASE as the physical address of the dedicated LED IP"
#endif
_Static_assert((uint64_t)LAB_GPIO_BASE <= UINT32_MAX - 3u &&
               ((uint64_t)LAB_GPIO_BASE % 4u) == 0, "Invalid address on Zynq-7000");

int main(int argc, char **argv)
{
    if (argc != 2 || (strcmp(argv[1], "0") && strcmp(argv[1], "1"))) {
        fprintf(stderr, "Usage: %s 0|1 (logic level)\n", argv[0]);
        return 2;
    }
    long page = sysconf(_SC_PAGESIZE);
    if (page <= 0) {
        fputs("Cannot determine system page size\n", stderr);
        return 1;
    }
    const uint64_t pa = LAB_GPIO_BASE;  /* channel 1 GPIO_DATA offset = 0 */
    const size_t delta = (size_t)(pa % (uint64_t)page);
    const off_t page_base = (off_t)(pa - delta);
    const size_t length = delta + sizeof(uint32_t);
    int fd = open("/dev/mem", O_RDWR | O_SYNC | O_CLOEXEC);
    if (fd < 0) {
        perror("open /dev/mem");
        return 1;
    }
    void *mapping = mmap(NULL, length, PROT_READ | PROT_WRITE,
                         MAP_SHARED, fd, page_base);
    if (mapping == MAP_FAILED) {
        perror("mmap");
        close(fd);
        return 1;
    }
    volatile uint32_t *port = (volatile uint32_t *)((uint8_t *)mapping + delta);
    *port = (uint32_t)(argv[1][0] - '0');
    int result = 0;
    if (munmap(mapping, length) == -1) {
        perror("munmap");
        result = 1;
    }
    if (close(fd) == -1) {
        perror("close");
        result = 1;
    }
    return result;
}

/* SPDX-License-Identifier: MIT
 * Linux userspace lab for an exclusively owned AXI4-Lite lab_regs block.
 * Register contract: ID (+0x00, RO), SCRATCH (+0x10, RW without side effects).
 * Supply the assigned lab_regs address from your XSA as -DLAB_AXI_BASE=0x...
 */
#define _FILE_OFFSET_BITS 64
#define _POSIX_C_SOURCE 200809L
#include <fcntl.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <unistd.h>

#ifndef LAB_AXI_BASE
#error "Define LAB_AXI_BASE using the address of lab_regs in your own XSA"
#endif

#define LAB_ID UINT32_C(0x4c414231)
#define SCRATCH_OFFSET 0x10u
_Static_assert(((uint64_t)LAB_AXI_BASE % 4u) == 0, "unaligned lab_regs");
_Static_assert((uint64_t)LAB_AXI_BASE <= UINT32_MAX - SCRATCH_OFFSET - 3u,
               "registers must fit in the Zynq-7000 physical address space");

int main(void)
{
    const uint64_t base = (uint64_t)LAB_AXI_BASE;
    const long page_size = sysconf(_SC_PAGESIZE);
    if (page_size <= 0) {
        fputs("Cannot determine page size\n", stderr);
        return EXIT_FAILURE;
    }
    const size_t delta = (size_t)(base % (uint64_t)page_size);
    const off_t page_base = (off_t)(base - delta);
    const size_t length = delta + SCRATCH_OFFSET + sizeof(uint32_t);

    const int fd = open("/dev/mem", O_RDWR | O_SYNC | O_CLOEXEC);
    if (fd < 0) {
        perror("open /dev/mem");
        return EXIT_FAILURE;
    }
    void *mapping = mmap(NULL, length, PROT_READ | PROT_WRITE, MAP_SHARED,
                         fd, page_base);
    if (mapping == MAP_FAILED) {
        perror("mmap");
        close(fd);
        return EXIT_FAILURE;
    }

    int result = EXIT_FAILURE;
    volatile uint32_t *id = (volatile uint32_t *)((uint8_t *)mapping + delta);
    const uint32_t actual_id = *id;
    if (actual_id == LAB_ID) {
        volatile uint32_t *scratch = (volatile uint32_t *)
            ((uint8_t *)mapping + delta + SCRATCH_OFFSET);
        const uint32_t saved = *scratch;
        const uint32_t pattern = saved ^ UINT32_C(0x5a5aa5a5);
        *scratch = pattern;
        const uint32_t observed = *scratch;
        *scratch = saved;
        const uint32_t restored = *scratch;
        printf("expected=%08" PRIx32 " read=%08" PRIx32
               " original=%08" PRIx32 " restored=%08" PRIx32 "\n",
               pattern, observed, saved, restored);
        if (observed == pattern && restored == saved)
            result = EXIT_SUCCESS;
    } else {
        fprintf(stderr, "Unexpected ID 0x%08" PRIx32 "\n", actual_id);
    }

    if (munmap(mapping, length) < 0) {
        perror("munmap");
        result = EXIT_FAILURE;
    }
    if (close(fd) < 0) {
        perror("close");
        result = EXIT_FAILURE;
    }
    return result;
}

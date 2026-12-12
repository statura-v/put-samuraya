#include "practice.h"

/* C1: change bits 6..4 of a plain word. See bits.md. */
bool set_mode(uint32_t *word, uint32_t mode)
{
    (void)word;
    (void)mode;
    return false;
}

/* C2: check a range in logical blocks. See emmc.md. */
bool blocks_fit(uint64_t capacity, uint64_t first, uint64_t count)
{
    (void)capacity;
    (void)first;
    (void)count;
    return false;
}

/* C3: validate one transition. No threads or I/O here. See ring.md. */
bool move_slot(enum slot_state *state, enum slot_state next)
{
    (void)state;
    (void)next;
    return false;
}

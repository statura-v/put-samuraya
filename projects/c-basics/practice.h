#ifndef PRACTICE_H
#define PRACTICE_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

bool set_mode(uint32_t *word, uint32_t mode);
bool blocks_fit(uint64_t capacity, uint64_t first, uint64_t count);

enum slot_state { FREE, WRITING, READY, READING };
bool move_slot(enum slot_state *state, enum slot_state next);

#endif

#include "practice.h"
#include <stdio.h>
#include <string.h>

static int checks;
static int failures;

#define CHECK(expr) do { \
    ++checks; \
    if (!(expr)) { \
        ++failures; \
        fprintf(stderr, "FAIL line %d: %s\n", __LINE__, #expr); \
    } \
} while (0)

static void bits(void)
{
    /* Literal wire values keep the test independent of the learner's masks. */
    const uint32_t values[] = {
        0x8000008fu, 0x8000009fu, 0x800000afu, 0x800000bfu,
        0x800000cfu, 0x800000dfu, 0x800000efu, 0x800000ffu
    };
    for (uint32_t mode = 0; mode < 8; ++mode) {
        uint32_t word = 0x800000bfu;
        CHECK(set_mode(&word, mode));
        CHECK(word == values[mode]);
        CHECK(set_mode(&word, mode));
        CHECK(word == values[mode]);
    }
    uint32_t word = UINT32_MAX;
    CHECK(set_mode(&word, 0));
    CHECK(word == 0xffffff8fu);
    CHECK(!set_mode(&word, 8));
    CHECK(!set_mode(&word, UINT32_MAX));
    CHECK(word == 0xffffff8fu);
    CHECK(!set_mode(NULL, 3));
    word = 0;
    CHECK(set_mode(&word, 5));
    CHECK(word == 0x50);
    word = UINT32_C(0xa5365a59);
    CHECK(set_mode(&word, 2));
    CHECK(word == UINT32_C(0xa5365a29));
    const uint32_t invalid[] = {8, 0x100, 0x10001, UINT32_MAX};
    for (size_t i = 0; i < sizeof invalid / sizeof invalid[0]; i++) {
        word = UINT32_C(0x2468ace9);
        CHECK(!set_mode(&word, invalid[i]));
        CHECK(word == UINT32_C(0x2468ace9));
    }
}

static void emmc(void)
{
    CHECK(blocks_fit(8, 0, 8));
    CHECK(blocks_fit(8, 7, 1));
    CHECK(!blocks_fit(8, 7, 2));
    CHECK(blocks_fit(8, 3, 0));
    CHECK(blocks_fit(8, 8, 0));
    CHECK(!blocks_fit(8, 8, 1));
    CHECK(!blocks_fit(8, 9, 0));
    CHECK(blocks_fit(0, 0, 0));
    CHECK(!blocks_fit(0, 0, 1));
    CHECK(!blocks_fit(0, 1, 0));
    CHECK(!blocks_fit(1, 3, 1));
    CHECK(blocks_fit(6, 4, 2));
    CHECK(!blocks_fit(6, 4, 3));
    CHECK(!blocks_fit(16, UINT64_MAX, 2));
    CHECK(!blocks_fit(16, 1, UINT64_MAX));
    CHECK(blocks_fit(UINT64_MAX, UINT64_MAX - 1, 1));
    CHECK(!blocks_fit(UINT64_MAX, UINT64_MAX - 1, 2));
    CHECK(blocks_fit(UINT64_C(1) << 34, UINT64_C(1) << 33, 512));
    const uint64_t boundary = UINT64_C(1) << 32;
    CHECK(!blocks_fit(8, boundary, 1));
    CHECK(!blocks_fit(8, 1, boundary));
    CHECK(blocks_fit(boundary + 1, boundary, 1));
    CHECK(!blocks_fit(boundary + 1, boundary, 2));
    CHECK(blocks_fit(UINT64_MAX, 0, UINT64_MAX));
    CHECK(!blocks_fit(UINT64_MAX, 1, UINT64_MAX));
    CHECK(blocks_fit(UINT64_MAX, UINT64_MAX, 0));
    CHECK(!blocks_fit(UINT64_MAX, UINT64_MAX, 1));
}

static void ring(void)
{
    static const bool allowed[4][4] = {
        {false, true, false, false}, {false, false, true, false},
        {false, false, false, true}, {true, false, false, false}
    };
    for (int i = 0; i < 4; ++i) {
        for (int j = 0; j < 4; ++j) {
            enum slot_state state = (enum slot_state)i;
            bool ok = move_slot(&state, (enum slot_state)j);
            if (ok != allowed[i][j]) fprintf(stderr, "transition %d -> %d\n", i, j);
            CHECK(ok == allowed[i][j]);
            CHECK(state == (enum slot_state)(allowed[i][j] ? j : i));
        }
    }
    enum slot_state state = READY;
    CHECK(!move_slot(NULL, FREE));
    CHECK(!move_slot(&state, (enum slot_state)7));
    CHECK(state == READY);
    state = (enum slot_state)7;
    CHECK(!move_slot(&state, FREE));
    CHECK(state == (enum slot_state)7);
    const enum slot_state invalid[] = {(enum slot_state)4, (enum slot_state)-1};
    for (size_t k = 0; k < sizeof invalid / sizeof invalid[0]; k++) {
        for (int i = 0; i < 4; i++) {
            state = (enum slot_state)i;
            CHECK(!move_slot(&state, invalid[k]));
            CHECK(state == (enum slot_state)i);
            state = invalid[k];
            CHECK(!move_slot(&state, (enum slot_state)i));
            CHECK(state == invalid[k]);
        }
    }
    /* Reuse the same object. A rejected request must not disrupt its cycle. */
    state = FREE;
    for (unsigned round = 0; round < 2; round++) {
        CHECK(move_slot(&state, WRITING));
        CHECK(move_slot(&state, READY));
        CHECK(move_slot(&state, READING));
        CHECK(!move_slot(&state, WRITING));
        CHECK(state == READING);
        CHECK(move_slot(&state, FREE));
        CHECK(state == FREE);
    }
}

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    if (strcmp(argv[1], "bits") == 0) bits();
    else if (strcmp(argv[1], "emmc") == 0) emmc();
    else if (strcmp(argv[1], "ring") == 0) ring();
    else return 2;
    printf("%s %s: %d / %d checks\n", failures ? "FAIL" : "PASS", argv[1], checks - failures, checks);
    return failures != 0;
}

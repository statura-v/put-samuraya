#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

bool expired(uint8_t start, uint8_t now, uint8_t delay);

int main(void) {
    /* A wider loop variable lets us stop after testing 255. */
    for (unsigned delay = 0; delay < 256; delay++) {
        for (unsigned start = 0; start < 256; start++) {
            for (unsigned elapsed = 0; elapsed < 256; elapsed++) {
                uint8_t now = (uint8_t)(start + elapsed);
                bool actual = expired((uint8_t)start, now, (uint8_t)delay);
                bool expected = elapsed >= delay;
                if (actual != expected) {
                    printf("FAIL start=%u now=%u delay=%u elapsed=%u expected=%d got=%d\n",
                        start, (unsigned)now, delay, elapsed, expected, actual);
                    return 1;
                }
            }
        }
    }
    puts("PASS timer");
    return 0;
}

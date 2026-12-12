#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

bool expired(uint8_t start, uint8_t now, uint8_t delay);

int main(void) {
    const unsigned intervals[] = {5, 1, 0, 100, 254, 255};
    for (unsigned i = 0; i < sizeof intervals / sizeof intervals[0]; i++) {
        unsigned delay = intervals[i];
        for (unsigned start = 0; start < 256; start++) {
            for (unsigned elapsed = 0; elapsed < 256; elapsed++) {
                uint8_t now = (uint8_t)(start + elapsed);
                if (expired((uint8_t)start, now, (uint8_t)delay) != (elapsed >= delay)) {
                    printf("FAIL start=%u now=%u delay=%u. Check boundary and wrap.\n",
                        start, (unsigned)now, delay);
                    return 1;
                }
            }
        }
    }
    puts("PASS timer");
    return 0;
}

#ifndef LAB_PHY_DECODE_H
#define LAB_PHY_DECODE_H
#include <stdbool.h>
#include <stdint.h>

typedef enum {
    PHY_IO_OK = 0, PHY_IO_BUSY, PHY_IO_TIMEOUT, PHY_IO_UNCERTAIN
} phy_io_t;

typedef struct {
    phy_io_t io;
    uint16_t value;
} phy_sample_t;

typedef struct {
    phy_sample_t id1_first, id2_first, id1_second, id2_second;
    phy_sample_t bmsr_first, bmsr_second;
} phy_samples_t;

typedef struct {
    uint32_t raw_id;
    uint8_t model, revision;
    bool link_now, autoneg_complete;
    bool first_link_low; /* first BMSR bit 2 = 0; not proof of a historical event */
} phy_report_t;

typedef enum {
    PHY_CANDIDATE = 0, PHY_BAD_ARGUMENT, PHY_TRANSPORT_ERROR,
    PHY_ID_UNSTABLE, PHY_ID_SENTINEL, PHY_TODO
} phy_result_t;

/* Student task. Priority:
 * 1. NULL s/out -> BAD_ARGUMENT. Zero any non-NULL out even on error.
 * 2. Any of the six samples not IO_OK -> TRANSPORT_ERROR.
 * 3. The two ID pairs differ -> ID_UNSTABLE.
 * 4. Stable full pair 0000:0000 or FFFF:FFFF -> ID_SENTINEL.
 * 5. Else CANDIDATE: assemble raw_id, decode model [9:4], rev [3:0]
 *    from ID2. Use BMSR second for link (bit 2), AN complete (bit 5),
 *    first for first_link_low. A candidate is NOT a verified PHY identity.
 * No status guesses from sample data. On error all output fields zero.
 * No MMIO, allocation, global state. Input and output must not overlap.
 */
phy_result_t phy_decode(const phy_samples_t *s, phy_report_t *out);
#endif

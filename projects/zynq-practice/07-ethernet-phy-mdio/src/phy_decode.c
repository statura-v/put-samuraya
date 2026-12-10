#include "phy_decode.h"

phy_result_t phy_decode(const phy_samples_t *s, phy_report_t *out)
{
    /* TODO: implement the contract in phy_decode.h, not MDIO transport. */
    (void)s;
    if (out != 0) {
        *out = (phy_report_t){0};
    }
    return PHY_TODO;
}

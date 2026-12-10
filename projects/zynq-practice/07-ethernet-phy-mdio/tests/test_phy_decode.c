#include "phy_decode.h"
#include <stdio.h>
#include <stddef.h>

#define S(v) { PHY_IO_OK, (v) }
#define E(e,v) { (e), (v) }
#define ZERO {0}

typedef struct {
    const char *name;
    phy_samples_t input;
    phy_result_t expected;
    phy_report_t report;
} test_case_t;

/* Synthetic identifiers; no claim about real hardware. */
static const test_case_t cases[] = {
    {"link and AN up", {S(0x1234),S(0x5678),S(0x1234),S(0x5678),S(0x0024),S(0x0024)},
      PHY_CANDIDATE, {0x12345678u,0x27,8,true,true,false}},
    {"latched-low first, up second", {S(0x1234),S(0x5678),S(0x1234),S(0x5678),S(0x0020),S(0x0024)},
      PHY_CANDIDATE, {0x12345678u,0x27,8,true,true,true}},
    {"link down second, AN set", {S(0x1234),S(0x5678),S(0x1234),S(0x5678),S(0x0024),S(0x0020)},
      PHY_CANDIDATE, {0x12345678u,0x27,8,false,true,false}},
    {"link up without AN complete", {S(0x8001),S(0x000f),S(0x8001),S(0x000f),S(0),S(4)},
      PHY_CANDIDATE, {0x8001000fu,0,15,true,false,true}},
    {"max model and revision", {S(0xabcd),S(0x03ff),S(0xabcd),S(0x03ff),S(0),S(0)},
      PHY_CANDIDATE, {0xabcd03ffu,63,15,false,false,true}},
    {"all ones", {S(0xffff),S(0xffff),S(0xffff),S(0xffff),S(0xffff),S(0xffff)}, PHY_ID_SENTINEL, ZERO},
    {"all zeros", {S(0),S(0),S(0),S(0),S(0),S(0)}, PHY_ID_SENTINEL, ZERO},
    {"ID1 changed", {S(0x1234),S(0x5678),S(0x1235),S(0x5678),S(4),S(4)}, PHY_ID_UNSTABLE, ZERO},
    {"ID2 changed", {S(0x1234),S(0x5678),S(0x1234),S(0x5679),S(4),S(4)}, PHY_ID_UNSTABLE, ZERO},
    {"unstable takes priority over sentinel", {S(0xffff),S(0xffff),S(0),S(0),S(0),S(0)}, PHY_ID_UNSTABLE, ZERO},
    {"timeout not FFFF", {E(PHY_IO_TIMEOUT,0xffff),S(0xffff),S(0xffff),S(0xffff),S(0xffff),S(0xffff)}, PHY_TRANSPORT_ERROR, ZERO},
    {"busy second ID2", {S(0x1234),S(0x5678),S(0x1234),E(PHY_IO_BUSY,0x5678),S(4),S(4)}, PHY_TRANSPORT_ERROR, ZERO},
    {"BMSR transport failure", {S(0x1234),S(0x5678),S(0x1234),S(0x5678),S(4),E(PHY_IO_UNCERTAIN,4)}, PHY_TRANSPORT_ERROR, ZERO},
    {"mixed sentinel halves only candidate", {S(0),S(0xffff),S(0),S(0xffff),S(0),S(0)},
      PHY_CANDIDATE, {0x0000ffffu,63,15,false,false,true}},
    {"non-status bits ignored", {S(0x1234),S(0x5678),S(0x1234),S(0x5678),S(0xfffb),S(0xffdb)},
      PHY_CANDIDATE, {0x12345678u,0x27,8,false,false,true}},
};

static bool same_report(phy_report_t a, phy_report_t b)
{
    /* Compare fields, never memcmp struct padding. */
    return a.raw_id==b.raw_id && a.model==b.model && a.revision==b.revision &&
           a.link_now==b.link_now && a.autoneg_complete==b.autoneg_complete &&
           a.first_link_low==b.first_link_low;
}

int main(void)
{
    size_t failures=0;
    const size_t n=sizeof cases/sizeof cases[0];
    for (size_t i=0;i<n;++i) {
        phy_report_t out={0xffffffffu,255,255,true,true,true};
        phy_result_t got=phy_decode(&cases[i].input,&out);
        if (got!=cases[i].expected || !same_report(out,cases[i].report)) {
            ++failures;
            printf("FAIL %s: status=%d expected=%d\n", cases[i].name,(int)got,(int)cases[i].expected);
        }
    }
    phy_report_t out={0xffffffffu,255,255,true,true,true};
    if (phy_decode(NULL,&out)!=PHY_BAD_ARGUMENT || !same_report(out,(phy_report_t){0})) {
        ++failures; puts("FAIL null input and output clearing");
    }
    if (phy_decode(&cases[0].input,NULL)!=PHY_BAD_ARGUMENT) {
        ++failures; puts("FAIL null output");
    }
    if (phy_decode(NULL,NULL)!=PHY_BAD_ARGUMENT) {
        ++failures; puts("FAIL both null");
    }
    /* Reuse the same result object across success -> error to catch stale state. */
    if (phy_decode(&cases[0].input,&out)!=PHY_CANDIDATE ||
        phy_decode(&cases[6].input,&out)!=PHY_ID_SENTINEL ||
        !same_report(out,(phy_report_t){0})) {
        ++failures; puts("FAIL repeated call clears stale report");
    }
    if (failures) { printf("FAIL: %zu / %zu cases\n",failures,n+4); return 1; }
    printf("PASS: all %zu cases\n",n+4);
    return 0;
}

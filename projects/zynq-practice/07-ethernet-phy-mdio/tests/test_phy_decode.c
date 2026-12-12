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
    {"AN set only in second sample", {S(1),S(0x0400),S(1),S(0x0400),S(4),S(0x24)},
      PHY_CANDIDATE, {0x00010400u,0,0,true,true,false}},
    {"AN cleared in second sample", {S(2),S(0xfa01),S(2),S(0xfa01),S(0x20),S(0)},
      PHY_CANDIDATE, {0x0002fa01u,32,1,false,false,true}},
    {"zero ID2 alone", {S(0x1357),S(0),S(0x1357),S(0),S(4),S(4)},
      PHY_CANDIDATE, {0x13570000u,0,0,true,false,false}},
    {"all ones ID1 alone", {S(0xffff),S(0x0010),S(0xffff),S(0x0010),S(0),S(0x20)},
      PHY_CANDIDATE, {0xffff0010u,1,0,false,true,true}},
    {"data FFFF is not an I/O failure", {S(0x1000),S(0xffff),S(0x1000),S(0xffff),S(0),S(0xffff)},
      PHY_CANDIDATE, {0x1000ffffu,63,15,true,true,true}},
    {"second ID is a sentinel", {S(0x1000),S(0x0200),S(0),S(0),S(4),S(4)},
      PHY_ID_UNSTABLE, ZERO},
};

static bool same_report(phy_report_t a, phy_report_t b)
{
    /* Compare fields, never memcmp struct padding. */
    return a.raw_id==b.raw_id && a.model==b.model && a.revision==b.revision &&
           a.link_now==b.link_now && a.autoneg_complete==b.autoneg_complete &&
           a.first_link_low==b.first_link_low;
}

static const phy_io_t faults[] = {PHY_IO_BUSY, PHY_IO_TIMEOUT, PHY_IO_UNCERTAIN};
static const char *const fields[] = {
    "id1_first", "id2_first", "id1_second", "id2_second", "bmsr_first", "bmsr_second"
};

static bool transport_test(size_t field, phy_io_t fault)
{
    phy_samples_t input = cases[0].input;
    phy_sample_t *sample[] = {
        &input.id1_first, &input.id2_first, &input.id1_second, &input.id2_second,
        &input.bmsr_first, &input.bmsr_second
    };
    /* Include faults coincident with an unstable ID or a stable sentinel. */
    if (fault == PHY_IO_TIMEOUT) input.id1_second.value ^= 1u;
    if (fault == PHY_IO_UNCERTAIN) input = (phy_samples_t){0};
    sample[field]->io = fault;

    phy_report_t out = {0xffffffffu,255,255,true,true,true};
    phy_result_t got = phy_decode(&input, &out);
    if (got == PHY_TRANSPORT_ERROR && same_report(out, (phy_report_t){0})) return true;
    printf("FAIL %s io=%d: expected transport error and cleared report, status=%d\n",
           fields[field], (int)fault, (int)got);
    return false;
}

int main(void)
{
    size_t failures=0;
    const size_t n=sizeof cases/sizeof cases[0];
    const size_t nfields=sizeof fields/sizeof fields[0];
    const size_t nfaults=sizeof faults/sizeof faults[0];
    const size_t total=n + nfields*nfaults + 4;
    for (size_t field=0; field<nfields; ++field) {
        for (size_t fault=0; fault<nfaults; ++fault) {
            if (!transport_test(field, faults[fault])) ++failures;
        }
    }
    for (size_t i=0;i<n;++i) {
        phy_report_t out={0xffffffffu,255,255,true,true,true};
        phy_result_t got=phy_decode(&cases[i].input,&out);
        if (got!=cases[i].expected || !same_report(out,cases[i].report)) {
            ++failures;
            printf("FAIL %s: status=%d expected=%d", cases[i].name,(int)got,(int)cases[i].expected);
            const phy_report_t want = cases[i].report;
            if (out.raw_id != want.raw_id) printf(" raw_id");
            if (out.model != want.model) printf(" model");
            if (out.revision != want.revision) printf(" revision");
            if (out.link_now != want.link_now) printf(" link_now");
            if (out.autoneg_complete != want.autoneg_complete) printf(" autoneg_complete");
            if (out.first_link_low != want.first_link_low) printf(" first_link_low");
            puts("");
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
    if (failures) { printf("FAIL: %zu / %zu cases\n",failures,total); return 1; }
    printf("PASS: all %zu cases\n",total);
    return 0;
}

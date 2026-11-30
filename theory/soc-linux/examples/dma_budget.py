"""Continuous RX model for an I/Q stream, one AXI path and a paused consumer."""

import argparse
import math


def positive(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError("expected a positive finite number")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample-rate", type=positive, default=30.72e6,
                        help="complex samples per second per active channel")
    parser.add_argument("--channels", type=int, default=2)
    parser.add_argument("--component-bytes", type=int, default=2,
                        help="stored bytes per I or Q component")
    parser.add_argument("--axi-bits", type=int, default=64)
    parser.add_argument("--axi-hz", type=positive, default=100e6)
    parser.add_argument("--active-fraction", type=positive, default=0.68,
                        help="fraction of cycles with a full accepted data beat")
    parser.add_argument("--ring-bytes", type=int, default=524288)
    parser.add_argument("--used-bytes", type=int, default=0,
                        help="occupied ring bytes when the consumer pauses")
    parser.add_argument("--pause-ms", type=float, default=2.0)
    args = parser.parse_args()
    if args.channels <= 0 or args.component_bytes <= 0:
        parser.error("channels and component-bytes must be positive")
    if args.axi_bits < 8 or args.axi_bits % 8:
        parser.error("axi-bits must be a positive multiple of eight")
    if args.active_fraction > 1:
        parser.error("active-fraction must be in (0, 1]")
    if args.ring_bytes <= 0 or not 0 <= args.used_bytes <= args.ring_bytes:
        parser.error("ring-bytes must be positive and used-bytes within the ring")
    if not math.isfinite(args.pause_ms) or args.pause_ms < 0:
        parser.error("pause-ms must be finite and nonnegative")

    input_rate = args.sample_rate * args.channels * 2 * args.component_bytes
    effective_axi = args.axi_hz * (args.axi_bits // 8) * args.active_fraction
    ingress = min(input_rate, effective_axi)
    free = args.ring_bytes - args.used_bytes
    pause = args.pause_ms / 1000.0
    produced = input_rate * pause
    reached_ring = ingress * pause
    added = min(free, reached_ring)

    print("Continuous model; decimal MB/s; no CPU drain during the pause.")
    print(f"Source payload:              {input_rate / 1e6:.3f} MB/s")
    print(f"Effective AXI capacity:      {effective_axi / 1e6:.3f} MB/s")
    print(f"Free ring space at start:    {free} bytes")
    print(f"Time until ring fills:       {1000.0 * free / ingress:.3f} ms")
    print(f"Produced during pause:       {produced:.1f} bytes")
    print(f"Added to ring:               {added:.1f} bytes")
    print(f"Ring occupied after pause:   {args.used_bytes + added:.1f} bytes")
    print(f"Beyond AXI capacity:         {produced - reached_ring:.1f} bytes")
    print(f"Beyond ring capacity:        {reached_ring - added:.1f} bytes")


if __name__ == "__main__":
    main()

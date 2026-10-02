#!/usr/bin/env python3
"""Make a MOL2 molecule exactly neutral without changing its coordinates or types.

The correction is distributed uniformly over atom charges.  It is intended for
the small residual introduced by fixed-decimal MOL2 charge output after
AM1-BCC; it must not be used to repair a chemically non-neutral molecule.
"""

from __future__ import annotations

import argparse
from pathlib import Path


ATOM = "@<TRIPOS>ATOM"
BOND = "@<TRIPOS>BOND"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--target-charge", type=float, default=0.0)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    lines = args.source.read_text().splitlines(keepends=True)
    atom_start = next(i for i, line in enumerate(lines) if line.strip() == ATOM) + 1
    atom_end = next(i for i, line in enumerate(lines) if line.strip() == BOND)
    atom_lines = lines[atom_start:atom_end]
    charges = [float(line.split()[8]) for line in atom_lines]
    original_total = sum(charges)
    offset = (args.target_charge - original_total) / len(charges)

    corrected = []
    for line, charge in zip(atom_lines, charges):
        fields = line.split()
        fields[8] = f"{charge + offset:.8f}"
        corrected.append(
            f"{int(fields[0]):7d} {fields[1]:<8s} {float(fields[2]):10.4f}"
            f" {float(fields[3]):10.4f} {float(fields[4]):10.4f} {fields[5]:<6s}"
            f" {int(fields[6]):4d} {fields[7]:<8s} {fields[8]:>12s}\n"
        )

    # Put rounding residue on atom 1 so the written MOL2 total is exact.
    written_total = sum(float(line.split()[8]) for line in corrected)
    first = corrected[0].split()
    first[8] = f"{float(first[8]) + args.target_charge - written_total:.8f}"
    corrected[0] = (
        f"{int(first[0]):7d} {first[1]:<8s} {float(first[2]):10.4f}"
        f" {float(first[3]):10.4f} {float(first[4]):10.4f} {first[5]:<6s}"
        f" {int(first[6]):4d} {first[7]:<8s} {first[8]:>12s}\n"
    )
    args.destination.write_text("".join(lines[:atom_start] + corrected + lines[atom_end:]))
    final_total = sum(float(line.split()[8]) for line in corrected)
    print(f"atoms={len(charges)}")
    print(f"original_charge={original_total:.8f}")
    print(f"per_atom_offset={offset:.12f}")
    print(f"final_charge={final_total:.8f}")


if __name__ == "__main__":
    main()

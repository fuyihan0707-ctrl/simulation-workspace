#!/usr/bin/env python3
"""Compose polymer and water ParmEd topologies into one GROMACS main topology.

The polymer topology supplies the GAFF2 [ defaults ] section.  The water
topology contributes only its atom types and moleculetype section, so TIP3P
does not replace GAFF2's 1-4 scaling for the polymer.
"""

from __future__ import annotations

import argparse
from pathlib import Path


def section_index(lines: list[str], section: str) -> int:
    marker = f"[ {section} ]"
    for index, line in enumerate(lines):
        if line.strip() == marker:
            return index
    raise ValueError(f"Missing {marker}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--polymer-top", required=True, type=Path)
    parser.add_argument("--water-top", required=True, type=Path)
    parser.add_argument("--polymer-count", required=True, type=int)
    parser.add_argument("--water-count", required=True, type=int)
    parser.add_argument("--output", required=True, type=Path)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.output.exists():
        raise FileExistsError(f"Refusing to overwrite {args.output}")
    polymer = args.polymer_top.read_text().splitlines(keepends=True)
    water = args.water_top.read_text().splitlines(keepends=True)
    poly_molecule = section_index(polymer, "moleculetype")
    poly_system = section_index(polymer, "system")
    wat_atomtypes = section_index(water, "atomtypes")
    wat_molecule = section_index(water, "moleculetype")
    wat_system = section_index(water, "system")

    contents = (
        polymer[:poly_molecule]
        + ["\n; TIP3P atom types under GAFF2 combination/scaling rules\n"]
        + water[wat_atomtypes + 1 : wat_molecule]
        + polymer[poly_molecule:poly_system]
        + ["\n; TIP3P molecule definition\n"]
        + water[wat_molecule:wat_system]
        + [
            "\n[ system ]\n",
            "DEM-NVP [DEM-NVP]20 x 8 in TIP3P water\n",
            "\n[ molecules ]\n",
            "; Compound       #mols\n",
            f"MOL              {args.polymer_count}\n",
            f"WAT              {args.water_count}\n",
        ]
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("".join(contents))
    print(f"output={args.output}")
    print(f"polymer_count={args.polymer_count}")
    print(f"water_count={args.water_count}")


if __name__ == "__main__":
    main()

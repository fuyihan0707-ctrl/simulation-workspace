#!/usr/bin/env bash
# Purpose: build the immutable one-chain, 0.812659 wt% DEM-NVP/TIP4P-Ice master box.
# Inputs: $1 is the reviewed existing 822-atom polymer.top; $2 is the matching polymer.gro.
# Outputs: a new build/<run-id>/ directory containing split topology assets, system.gro,
#          system.top, checksums, and build.log. Units are nm, kJ mol^-1, and e.
# Assumptions: GAFF2/AM1-BCC parameter set with SQM grms_tol=0.5; 38,447 TIP4P/Ice waters;
#              10.68 nm initial cubic box. This script calls GROMACS but never runs MD.
# Requirements: GROMACS 2023.2 or compatible; $GMX_BIN (default gmx); readable source files.
# Safety: refuses to write into an existing output directory; does not modify source assets.
# Author: Codex. Created: 2026-10-02. Related: ../docs/study_plan.md and tip4p_ice.itp.
set -euo pipefail

if [[ $# -ne 3 ]]; then
  echo "usage: $0 <reviewed-polymer.top> <reviewed-polymer.gro> <run-id>" >&2
  exit 2
fi
polymer_top=$1
polymer_gro=$2
run_id=$3
case_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
gmx_bin=${GMX_BIN:-gmx}
water_count=38447
box_nm=10.68
build_dir="$case_root/243 K/build/$run_id"

[[ -r "$polymer_top" ]] || { echo "missing polymer topology: $polymer_top" >&2; exit 2; }
[[ -r "$polymer_gro" ]] || { echo "missing polymer coordinates: $polymer_gro" >&2; exit 2; }
[[ ! -e "$build_dir" ]] || { echo "refusing to overwrite existing $build_dir" >&2; exit 2; }
mkdir -p "$build_dir"

# The ParmEd standalone topology contains [ defaults ]/[ atomtypes ], one MOL
# definition, then [ system ]/[ molecules ]. Split it so TIP4P/Ice types precede
# all molecule definitions in the new combined topology.
awk '/^\[ moleculetype \]/{exit} {print}' "$polymer_top" > "$build_dir/gaff2_forcefield.itp"
awk 'BEGIN{keep=0} /^\[ moleculetype \]/{keep=1} /^\[ system \]/{exit} keep{print}' "$polymer_top" > "$build_dir/polymer.itp"
cp "$case_root/common/tip4p_ice.itp" "$build_dir/tip4p_ice.itp"
cp "$polymer_gro" "$build_dir/polymer_source.gro"
cat > "$build_dir/system.top" <<TOP
#include "gaff2_forcefield.itp"
#include "tip4p_ice.itp"
#include "polymer.itp"

[ system ]
DEM-NVP [DEM-NVP]20 single chain in TIP4P/Ice

[ molecules ]
MOL 1
TOP

pushd "$build_dir" >/dev/null
"$gmx_bin" editconf -f polymer_source.gro -o polymer_centered_10p68nm.gro -c -box "$box_nm" "$box_nm" "$box_nm" > editconf.log 2>&1
# GROMACS 2023.2 cannot atomically rewrite a topology when its supplied path
# contains a space; `-p system.top` remains relative inside this run directory.
"$gmx_bin" solvate -cp polymer_centered_10p68nm.gro \
  -cs /usr/local/gromacs/share/gromacs/top/tip4p.gro \
  -o system.gro -p system.top -maxsol "$water_count" > solvate.log 2>&1
popd >/dev/null

grep -Eq "^[[:space:]]*SOL[[:space:]]+$water_count([[:space:]]|$)" "$build_dir/system.top" || {
  echo "solvation did not produce exactly $water_count waters" >&2
  grep -A8 '^\[ molecules \]' "$build_dir/system.top" >&2 || true
  exit 1
}
sha256sum "$polymer_top" "$polymer_gro" "$build_dir"/*.itp "$build_dir/system.top" "$build_dir/system.gro" > "$build_dir/SHA256SUMS.txt"
{
  echo "run_id=$run_id"
  echo "gromacs=$($gmx_bin --version | sed -n '2p')"
  echo "water_count=$water_count"
  echo "initial_box_nm=$box_nm"
  echo "polymer_atom_count=$(sed -n '2p' "$build_dir/polymer_source.gro" | tr -d ' ')"
  echo "coordinates_atom_count=$(sed -n '2p' "$build_dir/system.gro" | tr -d ' ')"
} > "$build_dir/build_manifest.txt"

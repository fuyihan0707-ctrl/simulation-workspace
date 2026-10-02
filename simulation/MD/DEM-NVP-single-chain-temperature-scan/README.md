# DEM-NVP single-chain temperature scan

## Scientific question

Does one hydrogen-capped alternating `[DEM-NVP]20` chain undergo an intramolecular
coil-to-globule transition on heating in dilute water? This study measures the
molecular precursor to LCST behaviour. It does **not** by itself model the
interchain aggregation that makes a macroscopic sample turbid or white.

The protocol follows the design of Tavagnacco, Zaccarelli and Chiessi, *Phys.
Chem. Chem. Phys.* **20** (2018), 9997-10010: one chain, a dilute water box,
and independent isothermal NPT trajectories rather than a temperature-ramp
trajectory. See `docs/study_plan.md` for the complete design and
`config/study_design.json` for machine-readable constants.

## Layout

- `config/`: numerical study definition only.
- `docs/`: rationale, execution gates, and analysis criteria.
- `parameters/`: reviewed single-chain AM1-BCC/GAFF2 assets only.
- `common/`: shared build and analysis programs only.
- `243 K/` through `323 K/`: self-contained, temperature-specific coordinates,
  MDP files, run records, trajectories, and analyses. These directories are
  created only after parameterization and water-model gates pass.

No output from the existing `DEM-NVP-8chains-20pairs` project is to be copied
into this project as simulation data. Its parameters may be used only as a
documented starting comparison.

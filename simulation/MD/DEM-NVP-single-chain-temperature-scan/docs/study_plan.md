# Study plan

## 1. Reference protocol to reproduce

The reference work used one atactic PNIPAM 30-mer in a 9 nm cubic box with
about 23,000 TIP4P/Ice waters. It minimized the dry chain, solvated and
minimized it again, then launched nine **independent** 300 ns NPT simulations
at 243--323 K in 10 K increments. It did not heat a trajectory continuously.
All windows began from the same extended chain geometry so that a previous
temperature history could not cause the apparent transition.

For the DEM-NVP model, `[DEM-NVP]20` has an inferred molar mass of 5674.725 g
mol-1 from the existing reviewed 8-chain composition. The PNIPAM reference
dilution is 0.812659 wt% polymer:

```
w_polymer = M_PNIPAM(30) / [M_PNIPAM(30) + 23000 M_water]
n_water = M_DEM-NVP (1 - w_polymer) / (w_polymer M_water)
```

This gives 38,447 waters before the final chain mass is verified. Scaling the
reference 9 nm cube at constant initial water density gives a 10.68 nm initial
cube. NPT may alter this length.

## 2. Mandatory gates before box construction

1. Freeze the existing whole-chain GAFF2/AM1-BCC screening parameter set with
   `grms_tol = 0.5`. Do not spend compute on a stricter SQM calculation in this
   scan; retain this setting in every run record.
2. Confirm zero chain charge, no missing GAFF2 bonded terms, molecular mass,
   atom order, and chemically reasonable backbone/side-chain dihedrals.
3. Use TIP4P/Ice for the requested 243 K endpoint only after a pure-water NPT
   check and a small DEM-NVP solvation check. It requires its own four-site
   GROMACS topology and must not be substituted silently by TIP3P.

The scan begins only if these records are retained in `parameters/`. A tighter
SQM reparameterization is reserved for later force-field sensitivity analysis
if this scan gives an ambiguous temperature trend.

## 3. Run protocol

For every temperature directory (`243 K`, `253 K`, ..., `323 K`):

1. Copy the same reviewed, dry extended chain coordinate set and build the
   same dilute solvated configuration; center the chain and orient it along a
   box diagonal to maximize distance from periodic images.
2. Create distinct velocities for each temperature. Do not pass a final
   configuration from one temperature to another.
3. Run solvent-relaxation stages before production: steepest-descent energy
   minimization, short restrained NVT, then unrestrained NPT until density and
   volume plateau. These stages are recorded separately and do not count
   toward the 300 ns production trajectory.
4. Run 300 ns unrestrained NPT at 1 bar with 2 fs time steps, constrained
   X--H bonds, PME electrostatics, and a Parrinello--Rahman barostat. Use the
   reference article's velocity-rescale temperature coupling for direct
   methodological comparison, while retaining complete MDP files and seeds.
5. Write energies every 1 ps and coordinates every 10 ps. This preserves
   structural time resolution while avoiding an unnecessarily large trajectory.

The production total is 2.7 microseconds. With about 116,000 physical atoms
(or about 154,600 topology sites when TIP4P/Ice virtual M sites are counted),
each window is much larger than the prior 60 wt% 8-chain box. A 1 ns GPU
benchmark must be measured on the selected server before scheduling all nine
windows.

## 4. Analysis and decision rule

Report each observable as a time trace, its 100--200 ns and 200--300 ns block
means, and its distribution in the final 100 ns. A thermal transition requires
the **coincident** changes below; no snapshot or cluster count is sufficient.

| Observable | Requested output | LCST-precursor signature |
|---|---|---|
| Chain dimensions | `Rg`, end-to-end distance, principal moments | Persistent decrease and a shifted/bimodal distribution on heating |
| Exposed area | total and group-resolved SASA | Decrease concurrent with `Rg` decrease |
| Water affinity | hydration number and polymer-water H bonds for DEM carbonyl/alkoxy O and NVP carbonyl O/N | Site-resolved loss or reorganization of hydration |
| Intrachain association | DEM ethyl contacts, backbone/side-chain contacts separated by contour distance, intrachain H bonds | Increase in long-contour-distance hydrophobic contacts |
| Water structure | first-shell water-water H bonds, local water density, residence times | Disruption/reorganization near hydrophobic DEM groups |
| Dynamics | backbone dihedral-state lifetimes and RMSF | Change in segmental mobility near the structural transition |

The reported single-chain transition temperature is the smallest temperature
window where the final-block distributions show a sustained, simultaneous
decrease of `Rg` and SASA together with increased long-range intrachain
contacts. It is not the experimental cloud point. If a single-chain response
is found, a separate dilute multi-chain project can then test aggregation and
the origin of whitening.

## 5. Scope and interpretation

This design tests a molecular mechanism under the reference article's dilute
condition, rather than the experimental 60 wt% gel composition. It answers
whether the current DEM-NVP parameterization supports temperature-driven chain
collapse. It cannot on its own establish macroscopic phase coexistence,
turbidity, or the influence of covalent crosslinks.

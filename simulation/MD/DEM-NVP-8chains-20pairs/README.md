# DEM-NVP eight-chain, twenty-pair sensitivity model

Chain-length sensitivity model with eight hydrogen-capped [DEM-NVP]20 chains.
At 60 wt% polymer it uses 1680 TIP3P waters. The 0 degree and 50 degree cases
are independent; a new full-chain topology and charge model are required.

## 50 °C construction status

The 50 °C case is defined in `50 degree/config/pilot_323K_8x20.json`:
8 `[DEM-NVP]20` chains (822 atoms per chain) and 1680 TIP3P waters in a
6.3 nm periodic construction box. Whole-chain AM1-BCC/GAFF2 parameterization
was completed with `grms_tol = 0.5`. The MOL2 rounding residual of `+0.010004
e` was closed uniformly over the 822 atoms (`−1.2170316e−5 e` per atom), so
the final single-chain charge is zero.

The server-side build has passed GROMACS 2023.2 `grompp` without `maxwarn`.
The next stage is GPU energy minimization from the generated `em.tpr`; no MD
trajectory has been run for this long-chain system yet. The MDP used only for
that preflight is stored in `50 degree/mdp/em_steepest_20261001.mdp`.

`tools/close_mol2_charge.py` has one responsibility: close a small MOL2
rounding residual while retaining atom order, coordinates and GAFF2 types.
`tools/compose_gromacs_topology.py` has one responsibility: combine the
separate polymer and TIP3P GROMACS definitions under GAFF2 global scaling.
Neither tool creates or overwrites a completed simulation run.

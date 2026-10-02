# 323 K (50 °C) single-chain window

This is the first complete isothermal production window for one hydrogen-capped
alternating `[DEM-NVP]20` chain in 38,447 TIP4P/Ice waters (0.812659 wt%
polymer), using the existing whole-chain GAFF2/AM1-BCC screening parameters
with `grms_tol = 0.5`.

It begins from the common minimized master configuration, with a distinct
velocity seed. It does not inherit a finite-temperature configuration from the
243 K window. The sequence is 200 ps NVT, 2 ns NPT density equilibration, and
300 ns NPT production at 323 K and 1 bar.

The intended result is a single-chain coil-to-globule test: persistent decreases
in `Rg` and SASA together with increased long-contour-distance intrachain
hydrophobic contacts. It cannot establish interchain aggregation, turbidity, or
macroscopic phase separation.

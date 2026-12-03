Actual three-dimensional native-cell reverse-flow regions
========================================================

Condition: nominal V=20 m/s, N=6000 rpm.
Cases: C1 baseline; C2 airfoil optimized.
Source: original Fluent case/data files read by PyTecplot, average_to_nodes=None.
No CFD iteration, initialization, mesh modification, or source-file write.

Region of interest:
  0.82 < X/R < 0.98
  0.75 < s/c < 0.98 on the upper-surface side
  0 <= d/c < 0.012
Geometry uses native section profiles between X/R=0.8 and0.98; there is no
extrapolation beyond the final station. Wall distance is the shortest distance
from each original cell centre to original blade-wall triangles.

u_c is the signed blade-relative velocity projected onto the fixed native
LE-to-TE chord axis at X/R=0.9, matching the earlier Fig.6 cut diagnostic.
The local-axis projection is retained separately as uc_local. In this region,
the negative-cell classification differs by about0.01% between these choices.

Each native_reverse_volume.npz retains:
  original source cell/node IDs, original FEBrick connectivity,
  actual volume-weighted cell centres and original CC absolute velocity,
  rotating-frame relative velocity and fixed/local chordwise projections,
  native wall triangles, exact negative-cell mask, and cell-union boundary faces.
The displayed region is the boundary of actual original cells whose u_c<0.
It is not a Gaussian cloud, single-cut extrusion, exact u_c=0 isosurface,
vortex-core boundary, or exact wall separation surface.

The original0.9-cut cell cache is an independent state/projection check:
  C1:218 common cells; position/absolute velocity exactly equal,
      u_c maximum difference5.51e-14 m/s.
  C2:189 common cells; position/absolute velocity exactly equal,
      u_c maximum difference5.68e-14 m/s.

The region's native negative-cell volumes are 2.6954241654e-9 m3(C1)
and4.6141746204e-9 m3(C2). These are thresholded cell volumes within the
stated ROI, not vortex volumes or a whole-blade separation metric.

Reproduction code: ../../../gpt/build_3d_reverse_volume.py from project root.
Run --render to use these compact datasets without reloading original CFD.
Run --extract C1 or --extract C2 only for a deliberate new extraction; the
script preserves an existing extraction and refuses to overwrite it.

Source sizes/mtimes, field hashes, boundary-scalar ownership, exact-copy
checks, common camera/color range, and rendered geometry are recorded in
the adjacent validation JSON files.

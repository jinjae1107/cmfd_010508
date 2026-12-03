Clipped upstream reference velocities: V20 / 6000 rpm C1 and C2
================================================================
Primary: farther patch, -1<=s/c<=-.6, |h/c|<=.30, at X/R=.1:.1:.9.
Alternatives: far[-.6,-.3], wide[-.3,-.05], farther_halfheight|h/c|<=.15.
The patch depends only on geometry; no positive-flow or force filtering.

CSV: clipped_upstream_reference.csv (72 case/station/window rows).
JSON: identical scalar records, original cut-triangle IDs, covariance matrices,
conditions, source paths/hashes, interpolation policy and interpretation limits.
NPZ: clipped_upstream_quadrature.npz stores every quadrature point, area,
parent cut-triangle ID and interpolated absolute velocity for reproduction.
Python: ../../gpt/build_clipped_upstream_references.py (from this folder).

Every native cut triangle is geometrically clipped against the exact patch.
Absolute velocity is linearly interpolated only within each existing cut triangle;
its area integral and covariance follow the cached piecewise-linear field.
Cylindrical components use each clipped fan triangle's physical centroid radius,
and are area-weighted centroid quadrature values. They are not original volume
cell-centre velocities. IDs refer to preserved cut triangles, not volume cells.

For wall-force projection, interpolate the absolute cylindrical Wa,Utheta,Ur
components versus X/R. Recompute Wt=Omega*r_target-Utheta at the native wall
element radius. Do not interpolate or hold a reference angle or Wt. Hold nearest
.1/.9 endpoint components for primary global integration and compare linear
component continuation separately. Endpoint-held reference values are explicit
diagnostic conventions, not measurements at the blade root/tip endpoints.

Cylindrical component covariance is spatial variation within each patch;
it is not a temporal/turbulent-fluctuation statistic.

This is a prescribed CFD external-flow reference, not a unique recovered BEMT
incident velocity or a unique 3D profile-drag/loss decomposition. Existing cached
data only; no CFD reader, engine, solve or source-file modifications.

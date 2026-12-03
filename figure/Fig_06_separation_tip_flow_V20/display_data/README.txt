Display-only wall-shear fields for the figure.
The current layout uses C1/C2/C3_walls_display_smooth_p50_w050.plt.
Native Tecplot Smooth: 50 passes, weight 0.5, fixed boundary, starting from
original Rotating Shear (variable 14), rather than an earlier smoothed field.
Only display variable 17 is smoothed. Original variables 1-16 and mesh
connectivity are retained. Black zero contours continue to use variable 14.
Earlier *_smooth_w025.plt files are retained as previous display data.
The manuscript calculations and statistics use the original data.

Velocity files in data/tecplot remain unchanged. All cases share these limits:
  (b) v_ch: -15 to 0 m/s; legend increment 5 m/s.
  (c) v_r:  -5 to 5 m/s; legend increment 2.5 m/s.
Colors outside these limits saturate at the endpoints; no cells or points
are removed. The original negative-velocity boundary is retained in (b).
Panel (c) retains original cell-centred radial-velocity scatter values.
The point index order is not a spatial mesh and is not smoothed.
Subscripts ch and r match the current manuscript nomenclature.

Run update_display.py with --output-dir to generate a staged native export.

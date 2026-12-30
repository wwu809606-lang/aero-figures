# Test a view before committing space

When the decisive distinction is small, compare its projected size under plausible views
using [view_check.py](../scripts/view_check.py). Run with the skill scripts on PYTHONPATH.
Use real pairs and the actual allotted space. The examples use illustrative values.

## Spatial relations

For a half-wing, test the root to tip, two alternative incident heights and a streamwise
distance. Use chord units and set the physical scale for each candidate at placement.

```python
from wing_geometry import Camera
from view_check import projection
pairs = [[(0,0,0), (0,0,.5)], [(-3,0,0), (-3,.25,0)], [(-3,0,0), (0,0,0)]]
for view, mm in [(Camera((0,1,0), up=(0,0,-1)), 20),
                 (Camera((0,0,1)), 18.75), (Camera((.39,.8,1)), 24)]:
    distance_mm, fraction = projection(view, pairs, mm)
    print(distance_mm, fraction)
```

The plan loses height, the root view loses span. An oblique view may separate both,
but shortens lengths. Use the section for a dimension and choose the companion view
by the remaining ambiguity. Zero distance can be useful when deliberate registration
is the point. Test occlusion, silhouettes and near/far order on the actual rendering.

## Plotted evidence

For a final-size rectilinear Matplotlib axes, try the following when two observations
at one station must be distinguishable. Use the measured coordinates and marker sizes.

```python
from view_check import plot_gap
gap_mm = plot_gap(ax, [[0.4, 1.03], [0.4, 1.05]], direction='y')
diameter_mm = 4 * 25.4 / 72  # a 4 pt marker before stroke
```

Compare the gap with the two marker radii plus their edge half-widths. If they overlap,
try open symbols, a matched residual or a keyed detail. For timing, measure along x.
For fields check displacement at a registered station against contour thickness and
source spacing. For paired samples try differences against zero. For combined panels
check whether adjacent frame times are distinct at the final width. Do not fabricate
precision, move measured coordinates or truncate difficult cases to improve clearance.
This tests projected separation only. Verify registration, uncertainty and actual ink.

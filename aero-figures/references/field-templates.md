# Mesh and CFD templates

Use [field_views.py](../scripts/field_views.py) for roles 04, 05 and L5. First read the chosen card and original together with [mesh views](mesh-views.md), [flow fields](flow-fields.md) or [linked comparisons](combined-results.md). Adapt the source composition to the project's evidence. In a roadmap, only supported input geometry, setup or discretization belongs here. Reserve all field results, response histories and spectra for quantitative figures.

Stage `field_views.py`, `aero_style.py`, `panel_art.py`, `mesh_edges.py`, `result_data.py` and `wing_geometry.py` together on the build script's import path. Declare these and source arrays in the job inputs. Record the file and array keys, run, reference frame, coordinate order, time or averaging, units, mask semantics, derived quantities, camera and processing steps. These functions check numerical consistency. Only the source records can establish provenance.

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "inputs"))
import aero_style as style
import field_views as fv

style.setup()
fig = style.canvas(width_mm, height_mm)
ax = style.panel(fig, *box_mm)
```

Each example below assumes fresh axes placed this way and named arrays read from the project. Use `style.export(fig, path)` after composition. Keep labels short, black and upright. Give measured fields a vector key on a separate axis. Preserve equal physical aspect, white paper, dark calibrated inks and black lines. Use `"1"` as a dimensionless unit and state the normalization. Give formulas with scripts their own suitable font size. At final width inspect every automatic label, including overlap with contours, adjoining panels and key ticks. Reposition or reflow as needed.

## 04 · Physical boundaries and real cells

Use `flow=(tail, head)` for a **documented incoming direction**. Both points use the panel's physical coordinates, in 3-D for projected views. An omitted direction adds no arrow. The length has no speed meaning. A window is always `(xmin, xmax, ymin, ymax)` in the native frame. A mesh window needs a positive length of at least one displayed edge. Projected arrows parallel to the sightline are rejected. Inspect short projected arrows at final size.

```python
fv.domain_view(domain_ax, patches, length_unit=unit, flow=inflow)
fv.mesh_view(wall_ax, nodes, cells, length_unit=unit, window=near_wall, wall=wall_edges)
fv.mesh_view(wake_ax, grid, length_unit=unit, window=wake, stride=display_stride)
fv.mesh_detail(parent_ax, detail_ax, nodes, cells, length_unit=unit, window=wake,
               tag="Wake", wall=wall_edges, boundary_only=True, flow=inflow)
cam = fv.Camera(eye=view_direction, up=up_hint)
fv.surface_mesh(surface_ax, xyz, faces, camera=cam, length_unit=unit, flow=inflow_3d)
fv.orientation_key(surface_ax, cam, origin=key_origin, length=key_length)
```

| Role | Data and reading test |
|---|---|
| `mesh.domain` | `patches` contains pairs of a physical boundary name and ordered N × 2 vertices. Split disconnected paths. Label both coordinates via `names` when different from x, y. Check one clearance from the actual datum and retain the flow direction. With dimensions alone label a schematic. |
| `mesh.wall`, `mesh.wake` | Pass N × 2 nodes and all conforming polygon cells as cyclic zero-based indices without a repeated endpoint. Alternatively pass the structured grid [j, i, xy] without cells and state both display strides (j, i). `wall` accepts an ordered contour or actual segments. Check two wall intervals or a transition from the refined corridor into coarse cells. |
| `mesh.domain_detail` | The same arrays drive both axes. The tagged rectangle and the detail limits are identical. `boundary_only=True` suppresses interior edges in the overview alone. Keep the real scale visible in both panels. |
| `mesh.surface` | Project actual N × 3 vertices and cyclic convex planar face loops. Include real solver cut faces only when available. Verify the near-tip edge count and whether the cut hides the critical spacing. Identify full or partial span. |

For curved, hanging or overlapping elements use the solver's actual edges and intersections. Avoid building connectivity from a point cloud. The projection is orthographic. Larger camera depth is nearer. For convex planar facets, compare depth across the actual projected overlap and draw the occluding face last. Edge-on faces have no visible area. The helper rejects crossing depth orders, coincident overlapping faces and cyclic occlusion. For those cases, warped faces, complex volumes or a critical obscured detail, use the solver's visibility-resolved vector export or a true section. Always check occlusion against the solver view. Numerical tests do not certify the geometry or the printed result. Screen coordinates give projected distances only. Keep the triad within the visible axes and verify the foreshortening of the inflow.

## 05 · Planes, masks, shared keys and vortex surfaces

**Check where the values live before dispatch.** `field_view` supports a fluid section such as J-05G. A wing **surface** pressure or Cp map such as J-05A requires the real surface faces and their actual node or face values. Use the project's visibility-resolved solver export with its camera, surface side, calibrated pressure key and reference scales. Check a physical station against the native surface data and inspect occlusion. Preserve an editable vector export for the master. If only a screenshot exists, keep it as evidence and report the missing surface export. Do not put surface samples on a rectangular field or colour a bare wire mesh. `Plane` accepts only `support="plane"`. No label check can infer the data location reliably.

```python
record = fv.Record(array_locator, physical_frame, run_id, calibrated_clock)
p = fv.Plane(x, y, data, quantity, value_unit, length_unit, names=coordinate_names,
             solid=solver_solid, walls=closed_sections, station=section_station, record=record)
scale = fv.shared_scale(comparable_planes, limits=physical_range, centre=reference)
fv.field_view(map_ax, p, scale, flow=inflow)
fv.field_key(key_ax, scale, orientation="horizontal")
```

Include `p` in `comparable_planes`. For exported cuts `station` is the pair (normal name, physical coordinate). Use `None` for a genuinely two-dimensional domain. The stored record identifies the source, reference frame, run and clock. These identifiers stay off the figure. When metadata are absent the code cannot verify those identities. Each plane uses strictly monotone rectilinear coordinate vectors, ascending or descending, and **nodal values[y, x]**. Keep the native sample order. Masked values and nonfinite samples remain gaps. `solid` is a separate Boolean array of identical shape, true inside the solid. An optional sequence of explicitly closed wall loops supplies exact white silhouettes with black outlines. Check these against the mask. In their absence the black mask contour is a half-grid indicator. A missing sample leaves a blank gap without a solid outline. Filled contours omit any quad touching an invalid sample. A crop must overlap at least one fully supported quad with positive area. Check the resulting margin near the wall. Use real element connectivity or a documented solver plane export for curvilinear, cell-centred or unstructured results.

The scale checks full unmasked extrema before any `window` crop. Choose limits covering all cases, plus an even `intervals` count for a signed comparison. A physical `centre` selects separate dark blue and red branches with a lightness step at the reference and dashed contours below it. Omit the centre for a sequential field. Key ticks and isolines share a formatter that prints the full exponent on each value when needed. Check a contour value directly against its key. When the centre is zero, only visible signed labels in the crop count toward identifying the sides. Missing signs are marked at supported native samples inside the crop. If the crop contains no such sample, enlarge it or place a checked contour label. Check all cues against the raw array and reposition any that collide. If automatic labels cover a critical feature use `label_levels=False` and add checked local level labels manually. Verify signs and the critical level in greyscale.

- **`field.pressure`** — name absolute pressure, gauge pressure or pressure coefficient. Record the reference pressure and dynamic pressure for a coefficient. Keep both surfaces and the stagnation region visible.
- **`field.velocity`** — distinguish speed from a signed component. Use a physical zero for reversal. A speed field alone supplies no direction or trajectories.
- **`field.vorticity`** — identify the curl component, positive normal and divisor. Keep one signed key across comparable planes. Preserve the sign of the source when changing views.
- **`field.vortices`** — use extracted 3-D triangles from the real volume. Name the criterion, sign, level, units, gradient treatment and instant. Check a nearby threshold and the region hidden behind the body.

```python
fv.iso_view(volume_ax, iso_vertices, iso_triangles, camera=cam, criterion=criterion,
            threshold=isovalue, criterion_unit=criterion_unit, length_unit=length_unit,
            body=(body_vertices, body_faces), flow=inflow_3d)
```

The optional body uses the same coordinates. Single dark vermilion denotes membership in the extracted surface. No strength is encoded. Keep level and camera fixed across cases. A separate colour variable requires actual surface samples and its own calibrated encoding. The rank test uses referenced vertices alone. Keep the native extraction record. Spatial rank alone cannot establish that geometry came from a volume.

## L5 · Compose quantitative views

**`layout.field_curve`** — for each condition stack plan and side planes on the wider side, with the corresponding history and an optional precomputed spectrum opposite. Use the same streamwise datum. Document the sampling window and spectral processing. This mode makes a case-level association only. With records supplied, the views must share a physical frame and run. Pass the signal record to check its run and physical frame as well.

```python
signal_record = fv.Record(signal_locator, signal_frame, run_id, calibrated_clock)
fv.field_curve([plan_ax, side_ax], history_ax, [plan, side], scale, signal_record=signal_record,
               labels=["Plan", "Side"], time=t, response=load, time_unit=time_unit,
               signal=load_name, signal_unit=load_unit,
               spectrum=(spectrum_ax, frequency, amplitudes, freq_unit, amplitude_name, amplitude_unit))
```

For an event comparison omit `labels` and give one field axis per selected signal row. Supply the available frames for **one** calibrated run, with their true timestamps. Each plane and the signal need a `Record` with matching run, physical frame and clock identifiers. Transform coordinate-dependent values into the same physical frame before pairing and keep the transformation record. Resolve clock offset and drift in the source. For large integer timestamps subtract a common origin in integer arithmetic before conversion or mixing with floats. Preserve the source integers. A timestamp rounded in an upstream floating-point array cannot be recovered here. Registration checks the physical station and in-plane axes as well as the coordinate frame. The nearest-frame lookup rejects ties, reuse, out-of-range events and excessive offsets. The ordinal tags pair signal points and maps. Each map gives the frame time. Keep signed timing errors (frame minus event) in the evidence and disclose offsets that affect the claim.

```python
signal_record = fv.Record(signal_locator, signal_frame, run_id, calibrated_clock)
indices, dt = fv.field_curve(event_axes, history_ax, frames, scale, time=t, response=load,
                             time_unit=time_unit, signal=load_name, signal_unit=load_unit,
                             frame_times=frame_times, event_rows=selected_rows,
                             tolerance=clock_tolerance, signal_record=signal_record)
```

**`layout.slices`** — mark the true station on the existing oblique view with the same camera. Place the enlarged orthogonal view alongside it. Use monotone x, y, z and arrays indexed **[z, y, x]**. The normal is x, y or z. The zero-based station index is native, without interpolation. Each returned plane retains the normal, physical station and supplied record. When the spatial axes come from `surface_mesh` or `iso_view`, the helper checks the same projection and length unit. For external solver views verify camera, origin and registration separately. The dashed outline is a locator overlay. Optional probe coordinates are actual N × 3 sites on that station. Separate the extraction criterion from the field measured on the cut.

```python
cut = fv.native_slice(x, y, z, volume, normal=cut_axis, index=station_index,
                      quantity=quantity, unit=value_unit, length_unit=length_unit,
                      solid=volume_solid, walls=closed_sections, record=record)
cut_scale = fv.shared_scale([cut.plane], limits=physical_range, centre=reference)
fv.field_slice(volume_ax, section_ax, cut, cut_scale, camera=cam, probes=sites_xyz)
fv.field_key(key_ax, cut_scale)
```

**`layout.conditions`** — align equal-size panel boxes in a nested row-by-column grid. Match rows by actual time or phase and columns by condition. Require identical native coordinates, frame, cut station, quantities and units for direct comparisons. For a deliberate cross-station comparison, display separately labelled `field_view` panels with the same calibrated scale. Never merge different stations into one event sequence. Pass `None` for a genuinely unavailable cell and exclude it from scale construction. Repeat at a fixed station order for additional sections. Add the corresponding 3-D views or distribution curves only from the same records.

```python
fv.field_matrix(axes_grid, plane_grid, scale, rows=phase_labels, columns=condition_labels)
fv.field_key(key_ax, scale)
```

For all linked views test a swapped case, station or adjacent frame against the physical records and recover one observation from the printed marks in both directions.

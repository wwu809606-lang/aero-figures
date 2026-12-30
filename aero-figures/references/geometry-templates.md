# Quantitative geometry templates

Use [geometry_views.py](../scripts/geometry_views.py) only for a separate calibrated evidence view under [the medium rules](illustration-workflow.md). A drawing to explain a wing, tap location or motion stays illustrative even with full CAD. Do not stage these helpers for that task. Roadmaps exclude measured or optimized results at any size.

The analytic half-wing helper is for a documented rectangular symmetric section only. Pass actual span, chord, thickness ratio and incidence explicitly. Use a case manifest that identifies the section convention, planform and source. Do not substitute the helper file as evidence.

## Bind the actual geometry

1. Read the source case, revision, units, handedness, section traversal, edge definitions and any transformation code. For several files, use a staged manifest identifying each file and its registration. Include the files, extraction code and helpers in the job inputs. Keep `geometry_views.py`, `wing_geometry.py`, `panel_art.py` and `aero_style.py` together on the Python import path. Call `aero_style.setup()` before creating fresh linear Matplotlib axes.
2. Pass `source=Source(path, locator, units, frame)` to every view. Use an existing nonempty project file or manifest, its exact locator, common length unit or normalization and physical frame. If the registered SHA-256 is available, supply it as `digest=` to check file identity. Reproduce the array from the registered input and extraction code. A matching digest alone cannot validate that conversion. Guides, previews and paper figures are ineligible. For a digitized source, stage its checked coordinates and transformation. Only use an analytic generator when the project defines that precise geometry, including closure and span. If the evidence is missing, return to [illustration selection](illustration-workflow.md) for the supported setup or omit the view.
3. Use `Profile(points, leading, trailing)` for each ordered wall, in traversal order with zero-based indices. A sharp edge has one vertex ID on an explicitly closed perimeter. Retain the final repeated vertex or repeat it only when source connectivity establishes the closing edge. An open perimeter must run between the actual trailing lips. Use `trailing=(upper_id, lower_id)` in that order regardless of traversal, only where the midpoint is the chord datum. The local chord normal determines upper versus lower. The gap stays open. For mixed sharp and blunt stations each lip rail meets the single sharp vertex. Check any change in closure against the source. Never bridge a flap gap.
4. Keep a right-handed frame with downstream +x, up +y and signed span coordinate z. Use N × 2 sections or a sequence of Nᵢ × 3 profiles at constant-z stations. Supply the root first and move outboard in strictly increasing **or** strictly decreasing z. Record the physical side, coordinate transformation and centre plane. Pass `center_z` explicitly for a displaced origin. It defaults to zero except in plan view, where it is required. Keep the sign of z. For a right-handed raw frame ordered downstream, span, up, transform to `(x_raw, z_raw, -y_raw)`. Swapping two axes alone reflects the object. Transform pivots, controls, directions and the camera consistently. Verify `span_sign`, `span_from_center` and the exposed `near_end` against the original.
5. Preserve all real edge breaks. These half-wing helpers assume straight interpolation of edge samples, parallel section planes and one surface per station. For an incompatible frame, curved cap, multi-element section or full aircraft, project the actual CAD edges instead. Never infer hidden surfaces or count a periodic cut as a wingtip.

For a calibrated thickness or twist comparison, use project variables from the data loader.

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "inputs"))
from geometry_views import Source, Profile, Camera, airfoil_geometry, wing_twist

src = Source(staged_manifest, object_revision_and_rows, units, project_frame)
foil = Profile(ordered_xy, nose_row, trailing_rows)
marks = airfoil_geometry(section_ax, foil, source=src,
                         camber=mean_line_xy, thickness=surface_row_pair)
sections = [Profile(p, le, te) for p, le, te in ordered_station_records]
cam = Camera(eye=view_direction, up=vertical_hint)
registered = wing_twist(wing_ax, sections, source=src, camera=cam,
                        center_z=centre_plane, axis=pivots_xyz, stations=selected_rows,
                        zero_direction=zero_vectors_xy, positive=project_pitch_sign,
                        station_labels=station_callouts, detail_ax=local_ax,
                        mm_per_unit=placed_scale)
```

## Select the operation

All helpers use equal physical scales. Pass the axes and the profile, profile sequence or vertex table as positional arguments. The remaining arguments are keywords. Returned arrays provide landmarks for labels and checks. Preserve calibration, units and scale. Use outlines only as references within the quantitative view.

| Role and callable | Required evidence and optional distinctions | Visible check at publication size |
|---|---|---|
| `airfoil.outline` · `airfoil_outline` | One profile. Preserve the supplied orientation and edge condition. | Trace both black surfaces from nose to tail. Check any gap before enlarging. |
| `airfoil.geometry` · `airfoil_geometry` | Adds the true chord. Optional `camber` is ordered mean-line XY. `thickness` must connect two different wall branches by row ID. Branches follow the traversal around the nose. | Check the station and actual measurement normal separately. Both endpoints can lie above the chord on a cambered section. Do not offset a coincident mean line. |
| `airfoil.incidence` · `airfoil_incidence` | Supply relative downstream `velocity` in XY. `radius_fraction` adjusts the drawn arc size only. | Extend the flow arrow and chord to the nose. Compare signed `incidence_deg` from chord to velocity with the source convention. Zero angle has no arc. |
| `airfoil.control_points` · `airfoil_controls` | Supply real XY `nodes` and optional `edges`. Omit the polygon if absent. | Match an off-wall control to its own row, without snapping it to the surface. |
| `wing.oblique` · `wing_oblique` | Supply a `camera`. This open line drawing shows end sections and true edge rails. | Follow the planform break to the correct tip. Use CAD visibility for a solid view. |
| `wing.planform` · `wing_planform` | No selected primary. Use project geometry, true `center_z`, `head`, `velocity`, `length` and optional station indices `stations`. The view from +y puts +x right and +z down. | Check the centre plane, half-wing side, root, tip and projected flow. Compare sweep on the project's specified datum. |
| `wing.inflow` · `wing_inflow` | Supply `camera`, 3-D arrow `head`, `velocity` and display `length` in geometry units. The plan view uses these same arrow arguments. | The projected arrow must follow the true incoming direction. Its display length carries no speed scale. |
| `wing.thickness` · `wing_thickness` | Supply `camera` and `cut='root'` or `cut='tip'` for the exposed near end. | Check the highlighted perimeter against the specified physical section. Identify a truncated cut in the caption. |
| `wing.twist` · `wing_twist` | Supply `camera`, one actual XYZ pivot per station in `axis`, ordered `stations` indices, the angle datum and sign. Optional `detail_ax` registers the first and last requested sections by translation alone. | Match the heavier near chord, dotted zero guides and actual pivot axis to their own stations. Never measure an oblique angle on paper. |
| `wing.ffd` · `wing_ffd` | Supply `camera`, real XYZ control `nodes`, `edges` and optionally the actual reference polyline `axis`. | Trace a control to its station and permitted displacement. Check near and far points separately. |
| `sensor.surface` · `surface_sensors` | Supply registered `vertices`, `edges` and `sites` mapping channel keys to vertex rows. Use XY or XYZ with the same `camera` as the body. | Trace a named site to the correct side and input channel. Resolve hidden sites with another view. |

For controls and sensors, `edges` are actual pairs of vertex IDs. Supply only the intended visible edges. Include registered interior sites as additional rows where necessary. No proximity search infers connectivity or surface membership. For either control template use a Boolean `primary` vector for a documented class split and optional `moves={node_id: displacement_vector}` in physical coordinates. A coefficient limit alone gives no physical displacement. For sensors use `active` for a documented subset and `labels={channel: (short_text, dx_pt, dy_pt)}` for selected upright black leaders. Give any class distinction a physical key. Keep internal channel identifiers off the figure.

For twist, `zero_direction` is a downstream XY vector or one such vector per **input** station. The default is +x. The dotted ray passes through each sampled nose and is parallel to that reference. With `positive='nose-up'` a chord tilted clockwise towards −y has positive pitch relative to the specified zero. Use `'nose-down'` for the opposite convention. These labels describe the physical XY frame on **both** sides. If the project defines rotations about an outward span axis, convert its sign independently for each side. `pitch_deg` uses each local zero and `twist_from_root_deg` subtracts the root pitch. Use parallel zero directions for a pure chord-to-chord comparison. Distinct zeros include their relative rotation in the result. Attach names at a minimum of two relevant stations with `station_labels={row: (short_text, dx_pt, dy_pt)}` or registered job labels. Identify the zero and sign in the key or caption.

## Verify before release

For wings, controls and sensors supply `mm_per_unit` at actual placement to reject unresolved projected root and tip separation, end thickness under a contour stroke and colliding marker centres. Omitting it leaves only numerical checks. These tests do not establish legibility. Use [view-check.md](view-check.md) to measure the critical pairs at final size, including local angle separation, which can vanish even when the end section is visible. Change the view, use a registered detail or omit an unsupported distinction. Keep real sites fixed.

Supply only the dimensions, local angle labels, motion bounds, headings and guides needed by the selected card. Use returned coordinates for their attachment points. Keep equipment illustrations separate from measured datums and bounds. Choose limits, title, frame, axes visibility, arrow size and margins at the job level. Inspect leader clearance, including the offsets on the plan view. Check at least one registered pair against the original coordinates and report any lost distinction. For ordered 2-D paths verify the exported strokes with [section_check.py](../scripts/section_check.py) as described in [engineering-fidelity.md](engineering-fidelity.md). Source existence, numerical checks and a camera projection cannot establish visibility, scientific identity or visual quality.

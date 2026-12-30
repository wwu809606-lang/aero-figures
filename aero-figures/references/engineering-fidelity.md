# Recognizable scientific objects at panel size

Identify the feature a reader must recognize at print size. Inspect the actual specimen or strongest description. Choose [the medium](illustration-workflow.md) by the claim. An unlocated probe, generic capsule or stock network fails when it hides that feature.

## Choose the most faithful permitted representation

1. **Inspect the native object.** Look for project coordinates, CAD sections, real mesh connectivity, optical layout, sensor table, fixture dimensions, frozen model inputs and transformation code. Reconcile the owner, stage and version first using [project-first.md](project-first.md). Check what this figure may show. A real optimized wing, measured trace or solved field is still a result even when used as a tiny roadmap icon.
2. **Choose the projection that exposes the operation.** Fit the view to the decisive contact, clearance, cross-section, station, sample or junction. Prefer a section to a solid when the wall is hidden. Preserve thickness, curvature, component joins, silhouettes, occlusion, orientation and sampling locations where supported. Use true dimensions and isotropic physical axes for a scaled section. Keep a common camera, clipping plane and datum across comparisons. Drop uninformative hardware before losing the landmark. See the [journal examples](engineering-examples.md).
3. **Check the illustration against the design.** Use equations, dimensions and boundary conditions to verify landmarks such as a plane crossing the body, a sensor footprint or an actuation slot. Identify schematic content in the caption. Omit unsupported detail and name any gap.
4. **Keep field claims separate.** Require data and calibrated mapping for measured or solved fields, even tiny ones. An analytical solution may explain an idealization with stated assumptions only when that is the task. Never use decorative streamlines, gradients, fake cells, invented contours or synthetic noise as substitutes for missing physics. A prescribed direction arrow is not evidence of a trajectory. A setup sketch cannot satisfy a request for the actual field.
5. **Spend space where identity is at risk.** If the key difference disappears at print width, choose a local section, properly registered enlargement or an aligned pair. Retain its parent landmark. Avoid stretching a thin foil or moving a sensor to improve visibility. Remove an interchangeable miniature if the operation reads better as a short phrase attached to its object.

### Check a schematic against a known design

Use a common physical frame to check the depicted parts. For a straight-edged swept half-wing with span measured from the root, compute the leading-edge offset from local span and sweep, then add the local chord for the trailing edge. Place the pivot from its specified datum. An axis parallel to the span through the root quarter chord generally does not follow the local quarter chord. Place a downstream probe station relative to the specified reference, then check clearance against the local trailing edge across the span. Flag a projected intersection. Check depth and motion before inferring collision. If the probe spacing is unknown, show the documented station without inventing a row of tips. A plan view plus an aligned root chord in side view can show both sweep and pitch. Do not imply a known section family from chord alone.

For a field-free flow mechanism, show cause, location and permitted response on the body. For example, start with the documented slot lips and local wall tangent. Attach the prescribed injection direction at the exit. If the downstream response is only hypothesized, keep it explicitly hypothetical and separate from a measured separation line. For a setup alone, stop at the inlet condition. Use the local wall shape and actual flow access to give the inset substance.

## Turn a generic block into a project-specific view

| Intended reading | Check in the repository | Design move |
|---|---|---|
| Input parameterization | Parameter order, sign, basis, closure and one unselected input | Carry the same upper and lower parameter groups through the actual generator to their respective surfaces. Inspect camber, trailing edge and incidence. Follow the surface traversal and patch connectivity. A lower surface can lie above the chord near a cambered trailing edge. After resampling, match the wall station rather than reusing the input row number. Never substitute a nominal designation for a fitted section. |
| Wind tunnel or instrument | Mount, wall, optical plane, stations and sampled side | Check the rig against its actual section. Show a support junction, probe tip or sight line where it constrains access. A view of the sensor body alone can hide the measurement location. |
| Wall resolution | Surface patch, cell connectivity and the exact distance definition used | Locate a wall segment, its first cell and the sampled point. A cell centre and a first off-wall node are different. Without connectivity, restrict the sketch to a documented distance construction. Do not infer convergence from cell density. |
| Model selection | Parameter sharing, destinations of labels, validation and test entry points | Trace a real input to its prediction heads and the operation choosing between models. If network topology is incidental, attach model names to that operation. Avoid arbitrary neuron counts and identical miniature trees. |
| Search and acceptance | Inspect the loop and first consumer of each constraint. Distinguish proposed, eligible and frozen records | Show the update on a defined variable or one documented vector construction. Link the proposal set to the screen at its real position. A one-dimensional distance construction may be the most accurate view of a high-dimensional criterion. Never silently carry a trial marker through selection as a winner. |
| Statistical or field comparison | Unit, acquisition event, matching key, coordinate frame and support | Preserve measured locations, matching and masks. Keep honest simple curves and points. Adding physical scenery cannot repair broken pairing. |

## What to record

For new explanatory plans and their supporting insets add a small **depiction** object inside each enabled figure_form.panel_choices entry except an attached criterion. Fill it from actual material. Use the existing source field for the project record. List all additional files in the view's sources. Retain mark as the observable landmark or operation and anchor as the shared datum. Use the same reasoning in quantitative plans through their existing provenance checks.

- Set `basis` and bind the source or asset per [view classification](illustration-workflow.md#classify-each-view-once).
- `locator` identifies the case or revision and relevant rows, station, part or branch. `construction` relates that record to a visible feature and its physical check. `limit` names the nearest unsupported inference.
- For a supporting detail with a spatial or conceptual parent set **link** in depiction. Use **crop** for the same spatial region from the same staged source, **registered** for distinct artifacts with proven correspondence, **context** for a related setup without verified co-location or **operation** for a nonspatial detail. Use the existing supporting_views entry to name the parent and explain the link. A crop needs the same source and slice in both views. A registered link also needs **registration** with file, locator and excerpt from a staged text record shared by both views, or the corresponding roadmap.evidence.sources ID. Verify the underlying version and common datum independently. An exact zoom requires the true footprint and scale. If its box would be unreadable, use a point leader or explicitly schematic locator. A context detail cannot use a magnifying box suggesting an exact crop.

Example for a wall inset from a documented mesh export, with the same source as its parent. Replace the description and identity with project facts.

```json
{
  "basis": "direct",
  "quantity": "Wall-normal first-cell spacing in millimetres",
  "locator": "Grid export, reference section, midspan slice, wall and first-cell edges",
  "construction": "Clip the actual edges about the wall station, preserve the wall tangent and use one uniform scale.",
  "limit": "The first cell is visible. No resolved shear or convergence follows from this setup.",
  "link": "crop"
}
```

## Verify at actual size

Inspect the grey crop with titles hidden, then the labelled page. In source_check trace one decisive landmark or relation from the project record to the placed asset, evidence or handoff. In visual_check locate it at final width, compare it with the source, identify any lost or invented feature and state what a stock replacement would obscure. Examine the weakest view, including supporting views. When a generic symbol loses nothing, remove it, attach the short term to its consumer or redesign around the actual operation. A physically correct simple cylinder, coordinate axis, canonical section, vector sum or connection diagram is sufficient when it preserves the distinguishing relation. Verify medium compliance separately. Judge visual quality by the visible engineering relationship.

For quantitative section evidence with ordered coordinates and corresponding stroked PDF line segments, inspect path numbers with `python3 scripts/section_check.py Figure.pdf --list`. Then use e.g. `python3 scripts/section_check.py Figure.pdf inputs/section.dat --paths 12 13 --anchors 0 200` with actual zero-based path and vertex indices. The input is two Cartesian whitespace-separated columns with optional # comments. Match the same traversal and two physically identifiable points. This reads the existing PDF and reports residual distances in print millimetres after a uniform scale, rotation and translation. Compare scale and incidence to the intended placement separately. Check the largest residual against source precision, line width and the feature being claimed. No universal pass tolerance. Inspect clipping, overlap, source identity and visible strokes manually. For resampled paths, curves, perspective or unequal vertex counts, compare corresponding physical landmarks in the intended projection instead. See [view-check.md](view-check.md) for quantitative views.

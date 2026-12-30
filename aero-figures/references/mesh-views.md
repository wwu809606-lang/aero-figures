# Mesh and domain views

Use [results.md](results.md#g--mesh-and-domain--mesh) for G04/G05 and the mesh_only setting. Choose the question first.

| Reader's question | Evidence and view |
|---|---|
| How far are the boundaries? | Draw the physical extent at equal aspect. Give coordinate origin, axes, scale, section or symmetry cut, incoming flow and the supported boundary condition on each patch. Separate the reference pose, pivot and swept envelope. Terminate each dimension at its stated datum, e.g. trailing edge or envelope limit. Verify that the signed spans close. |
| Which cells resolve the feature? | Pair a neutral overview with an equal-aspect detail of the same mesh, section and time. Show actual wall, wake or interface edges. Mark the source rectangle using the detail limits in parent coordinates. Repeat its letter or line pattern in grey. Keep the enlargement beside the domain if it could suggest a second object or refinement block. Keep leaders short and oblique to the surface so they cannot extend a plate. |
| Where does spacing change? | Identify each physical block or overlapping domain by extent and level. Check spacing across a named transition along a stated direction in physical units. For a graded mesh show a local range or adjacent spacings. Distinguish overlap, smooth growth and discrete refinement. A field of denser ink alone establishes none of these. |

## Spatial geometry

Choose the view by what could be confused. A planform locates the spanwise end of a surface treatment. Two treatments on opposite faces at the same chord station can project onto one line. Use a true section through both to resolve the faces. Keep the planform if extent also matters. Mark the cut there and register both views by the same local leading and trailing edges. Recover one station by projecting its section mark onto the local chord and dividing the distance from the leading edge by the chord length. Measuring horizontally on a tilted section can shift the apparent station.

If the question concerns how a local frame rotates around a curved tip, show the local axes on the surface alongside the body axes. Locate the tangent and normal at the actual station. A separate axis key loses that relationship.

Use `mesh` for a calibrated domain or computational grid, including an independently measured boundary without cells. Use `domain` for such a secondary quantitative view. A qualitative sketch uses `setup` and the [illustration workflow](illustration-workflow.md).

For a documented rectangular, untwisted symmetric four-digit section, stage [wing_geometry.py](../scripts/wing_geometry.py) in inputs. Use actual coordinates instead for exact geometry, camber, taper or sweep. The analytic section closes the trailing edge, a modelling choice to disclose. For example:

```python
from inputs.wing_geometry import Camera, half_wing
wing = half_wing(span=0.5, chord=1, thickness=0.15, alpha_deg=14)
cam = Camera(eye=(0.4, 0.8, 1))
xy, depth = cam.project(wing)
triad = cam.axes(length=0.3)
```

Plot xy at equal aspect. Larger depth faces the observer. The helper returns coordinates, not a visibility solution. Cross-check one dimension spanning different objects in the printed section, e.g. chord length divided by vortex radius. Use both chord endpoints. Its horizontal projection alone is shorter at incidence.

## What the source supports

- **Reference element.** To compare point placement, align the reference intervals and mark their endpoints so the reader can check which variables include them. The same reference points can map to elements of different sizes. Physical spacing requires the element mapping or physical coordinates. Keep the reference diagram separate from physical zooms.
- **Dimensions and counts only.** Draw a dimensioned schematic. Identify cells, intervals, nodes or an unspecified count. For uniform spacing use length divided by intervals. Two included endpoints give one fewer interval than nodes. State assumptions if the endpoint convention is unknown. Label derived pitch as nominal. Leave staggered locations, actual wall distances and connectivity unspecified.
- **Structured grid.** Record display strides for each direction and view. Use mesh_lines in [result_data.py](../scripts/result_data.py) to retain boundaries and named lines. Switching from every tenth line to every line of one level changes visibility only. Give a scale bar or coordinates in each detail. Report magnification only after checking final printed scale.
- **Unstructured or hybrid grid.** Trace the solver's ordered cell edges or face lists. Preserve triangles, quads, polygons and interfaces. Avoid Delaunay reconstruction, every-nth-cell sampling and diagonals added by rendering. If the overview fills in at print size, show tagged boundaries and blocks there and all edges in a smaller physical window.
- **Wall resolution.** For body-fitted layers take a documented wall station and local normal. Distinguish first cell thickness between faces from wall-to-centre distance. Check successive normal thickness ratios and the transition to the outer grid. Report wall units only from supported flow and wall data. For an immersed surface show how it cuts the background grid. Avoid implying fitted layers or convergence.

## Optional edge extraction

Stage [mesh_edges.py](../scripts/mesh_edges.py) in inputs. Pass all cells of a conforming linear 2-D mesh as cyclic vertex indices. The last vertex connects to the first automatically. A viewport selects original edges intersecting the window, including contacts. It creates no cut edges. With a NumPy coordinate array and a Matplotlib axis use

```python
from matplotlib.collections import LineCollection
from inputs.mesh_edges import mesh_edges

edges = mesh_edges(xy, cells, viewport=window)
for pairs, width in ((edges.interior, 0.22), (edges.boundary, 0.45)):
    ax.add_collection(LineCollection(xy[pairs], colors="#000000", linewidths=width,
                                     clip_on=True))
ax.set(xlim=window[:2], ylim=window[2:], aspect="equal")
```

One incident cell identifies an edge of the supplied mesh. Assign physical roles from source patch tags. Keep periodic mates and partition seams explicit. Use native face data for hanging nodes, curved elements, overlapping grids or 3-D cuts. The helper checks basic incidence only.

## Independent reading

At thumbnail size locate the actual body ends and distinguish every detail frame from a physical boundary in grey. With sources open, recover one clearance from its endpoints and match one wall station or crossing to both views. Recount intervals and check the display stride before accepting any refinement claim. If only geometry matches a reference, assess spacing against mesh data or the methods section independently.

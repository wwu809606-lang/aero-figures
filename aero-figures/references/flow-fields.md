# Flow fields

Read [results.md](results.md) for the selected V layouts and [experimental-results.md](experimental-results.md) for measurements. Apply these checks to quantitative field panels within other figures too.

Start with the claim a reader should locate on the object. Identify the section or surface, axes and positive direction, case, instant or averaging operation, units and reference scales. Check array order against a known physical location. Preserve native coordinates and masks. Compare registered views at equal physical aspect and consistent levels per quantity. Pointwise differences require common physical support and documented interpolation. A second variable earns space only if it helps test the claim.

When the law of an imposed field is known, an analytical section can clarify the initial condition. State the equation source, sign convention and normalization. Check a zero crossing or extremum independently. Separate the imposed field from the evolved solution. Test the actual sampled scale with the [grey contrast diagnostic](workflow.md#layout-at-publication-size) and check redundant sign cues on the rendered field.

## Choose the comparison before selecting snapshots

Would the answer change if the same fields were paired with different points on a load history?

- **Spatial evolution.** If the question is where a change appears, select registered planes that distinguish the candidate locations. Keep the raw field when persistent structure matters. Add a signed difference if that structure masks a weak change. A first-frame difference measures evolution within a run. Isolating an imposed disturbance requires a justified undisturbed reference, matched in phase where relevant.
- **Response at an event.** If the pairing matters, select events on the recorded signal and match fields by run and verified sample or clock. Repeat the event key on both views using [linked quantitative views](combined-results.md). Check whether swapping two snapshots would be detectable.

If the signal or mapping is missing, name the unresolved comparison. Show supported spatial changes by frame index and leave peak timing and lag open. Sparse snapshots alone cannot establish onset.

## Choose a physical cue

Use a bare field when the distribution answers the question. Add a cue only when the reader needs to recover a particular feature.

| Question | Evidence and limits |
|---|---|
| Where does the wake move? | For a few stations mark sampled minima of mean streamwise velocity in a justified transverse window. State the actual stations. A wake centreline needs a definition, such as a deficit centroid with specified reference, weights and integration bounds. Test sensitivity to support and competing lobes. Break tracks at ambiguity or jumps between branches. Distinguish a geometric axis, observations and any independent prediction. |
| Where do two quantities meet? | Label the isoline variable, level and units. Verify a crossing using bracketing samples, the interpolation rule and the registered background value. Preserve holes and cell connectivity. A zero streamwise velocity contour alone cannot establish wall separation. |
| How does the flow turn? | Use co-located in-plane velocity components for planar streamlines. Identify time or mean, projection, seed choice and direction. Stop at invalid support. In unsteady flow a streamline describes a frozen field. A trajectory needs time-resolved tracking. Use a consistent vector key for magnitude arrows. |
| Where does surface pressure change? | Identify side, orientation, pressure convention and the reference pressure and dynamic pressure for Cp. Mark suction and high-pressure ends. Surface traces require documented tangential data such as wall shear, since velocity vanishes at a stationary no-slip wall. Pressure colours alone supply no flow direction. |
| Where is a three-dimensional vortex candidate? | Use resolved volume data and a named criterion such as Q or λ₂. Report gradient treatment, threshold, units or scaling, and any separate colouring variable. Match viewpoint and criterion across cases. Check a nearby threshold and a section through an occluded feature. Planar vorticity alone cannot recover a three-dimensional core. |

## Optional section probe

Stage [field_features.py](../scripts/field_features.py) under job inputs if used. Call once per native rectilinear plane indexed by `[y, x]`. Both axes may descend. For example, given a justified open search interval in dimensionless coordinates,

```python
from inputs.field_features import section_extrema
p = section_extrema(x_d, y_d, mean_u_ratio, kind="min", window=(-1.2, 1.2))
```

Inspect `p.x`, `p.y`, `p.value` and `p.status` together. Each column returns a sampled extremum (`ok`) or NaNs for incomplete support (`gap`), competing values (`tie`) or a transverse endpoint (`edge`). Set `tie_atol` from the variable's resolution when justified. Its default detects exact ties. Retain gaps. An accepted sample may still be noise or a different lobe. The search window never crops the displayed field.

## Print and independent review

Distinguish solids, missing support, finite zeros and rare extremes. Preserve suspect boundary samples unless a documented quality rule excludes them. Give overflow bins explicit limits. Check the actual grey proof at placement size. Use a sign label, outline or registered enlargement if a rare class matters. A caption count suffices when only frequency matters. Move guides off critical cells. Keep each key adjacent to its row and check lightness direction.

Before seeing evidence, the reviewer should locate the comparison, direction and any ambiguous region. After sealing that reading, independently trace one feature and one adverse location from source coordinates through masks and levels to the rendered PDF. Test a swapped case or reversed axis. Report any limits on interpretation, including unknown normalization or unresolved edge artefacts.

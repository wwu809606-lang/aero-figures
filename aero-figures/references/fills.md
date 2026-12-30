# When to tint a region

For explanatory layouts, [group ownership](hierarchy.md#levels-and-colour) takes priority over generic white-ground and dark-ink defaults for background regions. Preserve contrast and calibrated scales.

Decide from the task. Name what the boundary encloses in one clause. Point to the input, equation, stage or membership rule that defines the region. If the only justification is decoration, remove the tint and strengthen the alignment.

| Reader task | Useful treatment | Failure to avoid |
|---|---|---|
| Follow several operators across branches | One region per meaningful subsystem or execution phase, with a heading. Keep common operators recognizable. | Alternating pale blue, pale green and dark green tokens for every step implies false categories. |
| Spot a subset across a matrix or linked panels | A fine black bracket spanning exactly its members, with a short label or distinct marker. | A dark banner can suggest magnitude or priority. Never imply importance by area alone. |
| Locate a physical material, integration domain, forbidden envelope or sampling window | Use the actual coordinates, give the physical criterion, and label the boundary. | Decorative approximation to a physical boundary changes the claim. |
| Enumerate steps, compare a few distinct routes, show angle conventions | Use white space, alignment, point symbols, true junctions, labels, simple arrows or a fine neutral outline. | Filled cards with a thick left accent or drop shadow turn every node into emphasis. |

Paper examples from the optional library: Nature #1240 groups correlated perception inputs and isolates the control policy. IEEE T-RO #924 uses labelled boundaries to distinguish adjacent subsystems. JFM #955 lets arrows and a geometric reference carry the explanation. Transfer the grouping logic and adapt the palette.

Run an ablation for a doubtful case. Keep geometry, labels, scales, data and arrowheads fixed. Toggle only the fill. At print size, in grey and in a thumbnail, identify which cross-row comparison benefits and whether the label or the data remain dominant. Prefer the simpler version if the fill adds no useful cue. A true data fill such as a pressure contour or a measured bar is governed by its scale and legend.

Worked cases in the local release: F03 and F04 already separate branches by row. Remove stage fills and rails. An earlier F10 table used a meaningful band across three related rows, but readers had to decode too many columns. The accepted design for internal testing uses three intersecting sets. Fills identify membership. Label each region, retain the outside count and state that area carries no numeric meaning. Always test whether a simpler representation would eliminate the need for a highlight. This is a task-specific decision. Do not mandate a fixed colour, tint count or surface percentage.

Run `python3 scripts/check_panels.py --json panels.json FIGURE.pdf` in the skill directory with absolute paths. It flags candidates for review. A hit requires documenting the mapping or removing the decoration. A clean scan cannot replace looking at the rendering. Only unexplained decoration is a failure.

For A2 apply [hierarchy.md](hierarchy.md) from plan through acceptance. Freeze the anonymous first reading before disclosing the brief. Missing visual hierarchy overrides all scores.

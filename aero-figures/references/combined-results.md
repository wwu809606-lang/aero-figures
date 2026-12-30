# Linked quantitative views

Use this guide when the conclusion requires moving between representations. Complete one reading task in the plan, e.g. “Locate the second lift minimum, find the corresponding wake plane and check which side carries the vortex.” Identify the **physical subject**, **decisive view**, **common identifier** and **most plausible wrong match** in the existing relations and tests. If aligned curves answer the question alone, keep a plot. For mixed results use the style and view records in [results.md](results.md) and [subfigures.md](subfigures.md).

## Give the decisive view space

- **When did the flow change?** Use C01 for a shared history or C06 for case-wise comparisons. Mark events on the history at their actual abscissae. Repeat each tag at the matching field. If the claim concerns the location of detachment, give the field enough width to resolve the wall and separation region first. A compact history can locate the instant. A global force and local pressure share a case and time only. Attribute a force contribution to a region only with the appropriate integration.
- **Where did the manoeuvre occur?** Use C03. Lead with the trajectory relative to a verified landmark, surface or reference frame. Choose the projection that separates the relevant branches. Show another projection when overlap hides the turn or out-of-plane motion matters. Mark travel direction along the ordered path. Use measured pose for attitude. A tangent cannot establish body orientation.
- **Which location explains this profile?** Mark the actual cut, side and positive direction on the wing or field itself. Repeat the station identifier beside the corresponding profile. If the field already locates the cut, a second outline adds little. Use a matching custom composition when neither selected layout fits.

Without photography, draw from coordinates, calibrated outlines or recorded tracks. A named moving point with axes and a direction cue can carry the observation. If a landmark is unlocated, retain the source origin and limit the claim. Never place the apparatus there by assumption.

At 178 mm try adjacent space and response views, keeping each case closer to its own trace than to its neighbour. At 89 mm stack each linked pair, repeating its key at the change of axis. Preserve equal physical aspect in spatial views. Keep directly compared views at common scale and orientation. If different projections best show different motions, label the planes locally and avoid comparing projected lengths across planes. Reflow or separate secondary material before shrinking a critical feature.

## Which operating points belong together?

If the reader needs only the change in a response, try a direct point comparison first. Share a baseline only when the settings actually coincide. Add maps to locate the optimum or show competing regions. Add cuts to show sensitivity along a control. Do not require all three views to report a few values.

For a parameter map linked to curves, use `mixed`, primary `plot`, style `custom` and kind `response_surface` for the map. Choose the comparison before selecting peaks.

- **Where does the optimum move?** Give comparable maps the same parameter bounds and response scale. Preserve gaps in coverage. Find each optimum over the full eligible samples before cropping. Label its coordinates locally when a broad contour hides the shift. Distinguish a sampled maximum from a fitted optimum.
- **What load accompanies peak power?** Give the load comparison priority. For example, read the thrust coefficient from the same row as each case's maximum power coefficient. Repeat the point key across views and label the load values if their difference is hard to read. Add a section for sensitivity, identifying the fixed control. A shared section through both peaks requires that control to coincide.
- **What changes at unchanged settings?** Match all control coordinates across cases. A common tip-speed ratio alone can hide a pitch change. Try substituting the other case's peak settings and check whether the figure makes the resulting difference in load detectable.

## Bind marks to records

Derive each repeated marker from one lookup by run and sample, station or event. For different clocks use the calibrated offset, drift and acquisition tolerance. [frame_indices](../scripts/result_data.py) returns frame indices and signed time errors within one run. Preserve unmatched events. With sample indices alone, avoid inferring elapsed time or speed. Distinguish an exposure interval or phase average from a single frame. Align guides only along a genuinely shared coordinate. Across a change from distance to time, repeat a shape or short tag.

For dense correspondence, encode the response directly along the path with a calibrated scale or mark ordered intervals keyed to the history. State which points can actually be read. Project vector components into the displayed plane and key their length separately from travel arrows. Keep case identity independent of scalar magnitude.

## Repair and test

When independent records end near the same tick, readers can assign all endpoints the same sample index. Label the last indices locally if their difference affects the comparison. A time tag near a minimum does not necessarily identify the minimum. Verify the true extremum against the marked sample. Name the subject and the physical landmark when known, define length and acceleration conventions, and preserve a partial orbit without completing it.

Freeze the anonymous first reading before revealing these checks. With labels restored at print size in grey, can the reader identify the subject, follow motion or station order and pair each response with its owner? Then trace a nontrivial event both ways across the rendered panels and verify its source row, units and sign. Try the other branch at the same position, the adjacent frame or another run with the same index. If it also fits, repair the visible key or narrow the claim. Distinguish approximate readings from exact identities. Record the observed misreading and its repair in the existing review.

## Response and fields in one row

**C06.** Inspect [Fukami & Taira, Fig. 2](structures/C06.pdf), original p. 3, [Nature Communications 14, 6480 (2023)](https://doi.org/10.1038/s41467-023-42213-6), © The Author(s), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). One intact page is included for inspection. It is distinct from J-06C, Fig. 3, the autoencoder.

- Horizontal reading follows one case from lift history to an undisturbed wake and two selected disturbed vorticity frames. The circle is higher than the triangle at 20° and lower at 30°. They identify frames within the row. Do not infer a common absolute time, fixed extrema or a controlled single-factor sweep from column membership.
- Vertical reading compares the same role at successive conditions. Put column headings once and the condition once per row. Give spatial evidence sufficient area. Reuse the spatial extent, crop, orientation, mask convention and calibrated colour limits for comparable fields. A common key is valid only for equivalent quantities. Separate categorical identity from signed field values.
- Determine events from the question before picking frames. Record run, case, observable, event definition, actual sample time and frame ID together. Check synchronization tolerance against the clocks. Show a discrepancy explicitly or remove an unsupported pair. Never pair by index across independent clocks. A reference is a separately verified matched case. Without it omit that column. If a common time trace is the main reading, prefer C01. If a curve alone answers the question, use the curve.
- The source uses pale context traces and coloured lettering. Retain its structure only. Use short black upright labels, black single traces and redundant marker shapes. For important ensemble spread use a registered distribution or legible distinct dark strokes with the denominator and uncertainty definition. Preserve the original time and amplitude scales.
- Check one run in both directions under the existing result check. Substitute the next row or interchange frames. Fail if the error remains undetectable. For a narrow column, wrap each case as a trace followed by its own fields with the same symbols. Never simulate missing measurements for a design or roadmap.

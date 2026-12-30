# Selected results and comparison figures

Select a [role and original](style-library.md), then use [field and mesh](field-templates.md), [geometry](geometry-templates.md) or [plot](plot-templates.md) helpers with actual project data. A paper example cannot supply missing values. Verify coverage, marks, axes, topology and scale after placement. Keep the quantitative reference checks below.

Use the scientific question to select a view. Read the matching section and the planning notes below. Codes refer to a particular manuscript figure. Run `python3 scripts/result_styles.py E04` from the skill to find its DOI, source page, verified local PDF when present, selected aspects, print palette and review test. Use `--family field` to list alternatives and repeat `--exclude-doi DOI` for held-out work. Before a blind test follow blind-drawing.md, check article aliases and skip matching sources. Use another paper when necessary.

## Choose the evidence before the style

Apply the [main comparison test](composition.md#choose-the-main-comparison) first. Choose by scientific role before looking up example codes. A different primary question can legitimately lead to a different view with the same data. Read the relevant guide for each role during planning and again after the independent first reading. Choose one observation the reader must locate. Compare the candidate view against a plausible simpler one using the same underlying cases. State what each view reveals and sacrifices. Record the choice in the existing question, risk, layout, alternative and relation tests. Distinguish these design options from the user's confirmed references.

| Task | Guide and reading test |
|---|---|
| Measurements and estimates | [Measurement views](measurement-views.md). Recover a signed discrepancy on matched support and check whether timing or spread matters. |
| Physical field | [Flow fields](flow-fields.md). Locate a supported feature, then check an adverse point against the raw mask and scale. |
| Discretization or boundaries | [Mesh views](mesh-views.md). Recover a view's bounds, boundary role and actual spacing or stated schematic convention. |
| Paired effects, distributions or intervals | [Statistical comparisons](statistical-results.md). Recover the denominator, missing units, direction and a possible ranking reversal. |
| Linked views | [Combined results](combined-results.md). Trace one event or station both ways and try to match the wrong frame, branch or run. |

These preferences apply to the roles below. Original counts, paper colours, particular cases and geometry are examples. A shorter series, different number of stations or another physical observable can justify a different arrangement. Keep the user's requested scope, scientific semantics, and the existing R2/A2/P2/F1 rules for explanatory diagrams.

## E · Experimental results · plot

| Code and observation | Transfer and failure test |
|---|---|
| E02 · JFM Fig. 4. Phase sweep, observed points, processed signal, theory, quasi-steady reference. | Align a full cycle to a measured trigger. Use green and blue for excitation types and quiet grey for the reference. Separate raw marks, smooth fits and dashed predictions within each family. State smoothing and phase delay. Re-read one peak and its timing from raw data. Do not close a missing cycle. If incidence reverses, preserve branch and acquisition order. |
| E03 · PR Fluids Fig. 11. A grey exposure window sits behind cool uncontrolled and warm controlled traces. | Use a hue family per intervention, with ordered shade and independent dashes or markers for strength. A small row-by-column key suits crossed factors. Place the window only from trigger data, label what enters or exits, and state the nondimensional time origin and divisor. Test an adverse excursion after the event. A window and an uncertainty interval have different meanings. |
| E04 · AIAA Journal Fig. 15. Station profiles compare measured points and two predictions. | Order small multiples by the actual section coordinate. Keep limits and line identities fixed. Use neutral open measured points, a blue reference prediction and a red candidate with different strokes or symbols. Distinguish sides of the airfoil and label any inverted pressure axis. Keep a difficult station. Compare at matched coordinates, preserving gaps. Add a zero-referenced residual only on matched support. |
| E05 · PR Fluids Fig. 5. Aggregate reconstruction error linked to spatial errors. | Use separate line and marker cues for black and purple curves, a common calibrated, ordered scale of dark inks, and selected maps keyed to their precise abscissae. Move maps outside the axes if they obscure data. Identify weights, mask and reference. Distinguish full-order reconstruction from an independent measurement. Verify the worst local region even if the mean is small. |

Check experimental-results.md for source handling. E05 uses both plot and field review. A repeated experiment with a pairing question may need a paired-difference plot instead of any of these views.

## V · Fields · field

- **V01, AIAA Journal Fig. 11, all three aspects.** Compare registered surface views at equal scale with one pressure key, thin dark surface streamlines and labelled station guides on a reference view. The source moves from warm low pressure through light yellow to cool high pressure. Keep endpoints explicit. Choose a meaningful transition from the physics, never an implied zero at an arbitrary midpoint. Check that streamlines derive from the documented tangential vector field. Without such data omit the lines. A projected field cannot stand for surface pressure.
- **V02, Nature Fig. 2, layout only.** Rows identify sources, columns lock the same phases. Preserve a physical mask for missing measurements and use an identical velocity arrow scale if vectors are displayed. Check synchronization, any registration transform and the normalized section before comparing a feature.
- **V03, JFM Fig. 4, layout only.** Use one scalar plane with an isoline overlay of a second variable. Group by operating condition, then order section and time consistently. Test an isoline crossing against both source arrays. Separate views if the overlay conceals the feature.
- **V05, PR Fluids Fig. 1, layout only.** Keep conditions in columns and quantities in rows. Match ranges within rows, using separate keys across different quantities. A mean and a mode have separate meanings. Compare modes only after checking ordering, normalization and sign or phase ambiguity.

Choose a quantity-appropriate map independently for the three layout-only cases. Mark the solid separately from missing support. Use comparable axes, pressure conventions and masks. Retain measured support where sources differ. State saturation explicitly. Use equal physical aspect, vector contours, and labelled sign or level cues that survive grey reproduction. Check that the colour bar is vector too.

## G · Mesh and domain · mesh

**G04, JFM Fig. 1, all three aspects.** Let a faint neutral mesh reveal the real topology. Put one registered inset at the feature governing resolution. In the source the near-wall velocity and density-gradient magnitude use different scales. Use a signed scale for a directional quantity and a lightness sequence for a magnitude. Give each quantity a key and identify any change of range between parent and inset. Draw the inset from the same cells, mark its physical limits and distinguish actual spacing from display strides in each direction. Review the first layer, growth and one feature crossing in source coordinates. Never infer convergence from appearance.

**G05, JFM Fig. 2, layout and details only.** Show global boundaries and a near-wall or wake enlargement on one side. Align the relevant physical cuts and probe on the other. Mark the actual sampling site and its coordinate convention. Use separate labels for instantaneous, time-mean and fluctuating quantities. Select colour independently and restore calibrated keys for quantitative comparisons. The C topology applies only to an actual C grid.

For a domain-only request, retain far-field extent, inlet/outlet, wall and symmetry or periodic boundary roles as supported. Use full-wing or half-wing labels. When cells are available, use their real geometry for the enlargement. Without cells, show supported boundaries or a geometry detail and state the missing mesh evidence. When no flow field is shown, set `"mesh_only": true` inside the G04 or G05 style and explain the adaptation in its `adaptation` string. This keeps the mesh check and skips the absent field. Actual field subviews still trigger field review. Preserve connectivity on unstructured grids. Sampling every nth cell is not a valid substitute for mesh topology.

## S · Statistics · statistics

**S03, AIAA Journal Fig. 10, all three aspects.** Use cumulative error distributions when the reader needs the fraction meeting an accuracy threshold or the adverse tail. The original separates interpolation from extrapolation by row and low from high uncertainty by column. Split only on recorded, meaningful strata. Identify methods in raspberry and blue with redundant mark or direct label cues. Distinguish error of the predicted mean from error of the predicted spread by solid and dashed lines. A ribbon needs an estimated interval, named estimator and sampling unit.

For empirical curves sort distinct errors within the stratum. Plot the proportion at or below each threshold, including ties. Preserve the first jump and the upper tail. Show the sample unit, n, missing and failed cases and the rule for their treatment. A log axis cannot silently drop exact zeros. Use common thresholds and align axes for visual ranking, or explicitly label different supports. Recalculate one fraction by counting the source records. Avoid a claim of uniform superiority when curves cross.

Only S03 was selected for statistics. For paired changes join by actual ID and show signed differences with zero, or within-unit connections. For spread show observations and a defined summary. For interval estimates identify the estimand and independent resampling level. A marginal distribution cannot identify paired wins. Keep failed or unmatched units accounted for separately.

## C · Combined results · mixed

**C01, JFM Fig. 4, all three aspects.** Use a wide load history above an aligned matrix of registered snapshots. Order rows by condition and columns by event time or phase. Use warm and cool families for opposing conditions, a quiet reference and consistent case labels or thin row keys. Keep the signed field scale physically independent of the case key. Retain a common calibrated field bar. Use time tags or ticks when equal-width columns represent unequal time gaps. Label different phase origins. Check a peak against a source frame using the actual timestamp and offset. A swap between two rows or frames should be detectable.

**C06, Fukami & Taira, Nature Communications 14, 6480 (2023), Fig. 2, layout and details only.** Use a compact response in each row when the reader follows that case to a reference and selected instantaneous fields. Choose C01 when a common time axis is the main comparison. See the [original page](structures/C06.pdf) and [matching rules](combined-results.md#response-and-fields-in-one-row). Use `python3 -B scripts/result_styles.py C06` to locate the verified PDF. Stage it as a reference under the normal mixed-result plan. Source page 3 is page 1 of this one-page extract. Do not use the original light traces as a palette or its data as evidence.

**C03, Nature Fig. 4, all three aspects.** Anchor a sequence in the actual apparatus and motion. Use time-stamped observations, a trajectory with start and end, then registered attitude or load histories. Keep the event strip distinct from the stacked signals. In the source orange, light blue and navy distinguish roll, pitch and yaw. Use that hierarchy with labels and a restrained reference line. Mark coordinate frame, time zero, scale and angle convention. Do not align unrelated flights by eye or hide drift. The original includes photography. For the vector master use recorded vector tracks, measured poses or calibrated geometry. Keep source photographs as separate evidence. If photographs themselves are essential, disclose the format conflict and agree on an explicit exception before claiming a vector release.

## Planning, rendering and review

Use the selected aspects in [result-styles.json](result-styles.json). Codes with colour include adaptable print suggestions derived from the observed roles. These are neither sampled colour mandates nor a generic colour cycle. Where colour was not selected, choose it from the quantity or a separate explicit preference. Do not silently import unselected borders or details. User changes to the current task take precedence. Document them separately in the application or a custom style.

Add a style to the normal workflow.md plan when using a selected reference. Example for mixed results:

```json
"style": {
  "code": "C01",
  "primary": "plot",
  "aspects": ["layout","colour","details"],
  "reference": "references/C01.pdf",
  "application": "Link each lift history to its measured condition and registered vorticity snapshots.",
  "test": "Can the second minimum be traced to the correct case and actual frame?"
}
```

Use the same object without primary on plot, field, mesh or statistics. Use only the applicable selected aspects. For a subordinate view, add its object under plan.result_views as a list and identify the panel in application. Include its reference in plan.references. Stage original PDFs under the job. The lookup returns a path only if the crop matches its recorded hash. For full papers or other versions record the correct page in the reference and explain the replacement in style.adaptation. Verify the graphic and caption independently. For an unmatched mixed result, use code custom with primary, reference, application, test and override explaining the scientific reason. A generic single-family job can use the existing unstyled workflow.

For a parameter map linked to a curve, use mixed with primary plot, a matching custom reference and subfigure kind `response_surface` for the map. Identify both axes, fixed conditions, sampled support, feasibility mask and the selected section in the existing encoding and test. A parameter plane does not become a spatial flow field because it uses contours. If physical fields also appear, include those views separately. See [combined results](combined-results.md).

Use quantitative lettering and the real view inventory for mixed results. For C01 or C06 include a plot or curve and field. For C03 include a motion record and another used view. Mark algorithm as omitted when absent. Use review_families for further roles. A result figure needs no invented method stage. Record a visible comparison and how swapping a case could mislead in operation_visible and substitution_test. Inspect the generated result.CODE checks, view crops and original references after the blind read. Evidence for each check belongs in the reviewer’s checks, along with a primary style verdict. No script can certify the physical match.

For a sampled working point, `extreme_rows(values, eligible=mask, mode="max")` in result_data.py returns all tied source indices on the full eligible support. Call per condition before cropping or rounding. Use the same indices to fetch coordinates and other responses. Keep distinct samples separate from fitted optima and do not break ties silently.

Optional [result_data.py](../scripts/result_data.py) helpers work on real arrays. Stage used helpers in inputs and import from there. Use event_band with measured limits, field_levels for common contour boundaries with explicit physical limits, mesh_lines for display indices on structured grids, error_curve for unweighted ECDFs, and frame_indices for unique nearest frames from one calibrated clock. Check matches by run first and use an acquisition-based tolerance. Use experiment.py for paired units, missing traces and source checks. These helpers never infer absent data or run a solver.

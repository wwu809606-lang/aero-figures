# Choose scientific views by the question

For new explanatory designs [invent and compare views](view-options.md) before committing to the layout. Test the strongest missing detail even when using exact notation or an existing subject.

Choose the [decisive object](panel-content.md) before assigning frames. Use the existing inventory and validate at plan lock.

For new architecture, roadmap, mechanism, method and mixed plans identify the claim, its strongest competing reading and the source that distinguishes them. Preserve the scope of local edits.

Check [engineering fidelity](engineering-fidelity.md) at final width. Match version, registration, scale and visible landmarks.

## Framework insets

For framework work in any domain, reserve **子图** for an explanatory picture embedded in its parent figure.

- **Simulation** uses traceable output or a faithful rendering of simulation data. Check the variable, conditions, orientation, scale and source. A chart summarizing scores, an isolated legend or a decorative thumbnail does not qualify.
- **Observation or physical sample** includes raw input, specimen or apparatus and measured output. Identify which of these it documents. State when the view contains both measured marks and inferred or simulated marks. A fitted trace is not a direct observation. Report these separately. Photographs and measurements do not enter the framework inset count unless they qualify independently as explanatory illustrations. Only embedded simulation imagery and explanatory illustrations count. Cross-check visible counts and identifiers against the source, especially after a crop. Flag discrepancies in the record before using the disputed detail.
- **Schematic** depicts an object, spatial structure, mechanism or transformation. Its content may be a verified existing illustration or an original illustration made under the subject workflow. The medium alone proves nothing. A generated flowchart is still a flowchart.
- Cover the panel title and explanatory text. Point to the object, the feature or change the image makes visible and the operation it explains. Remove just the picture. What becomes harder to understand? If the only loss is a name, a numeric expression or routing, classify it as local layout. A rendered sample with its active region highlighted can qualify. A box labelled “sample”, a stack of named modules, a connection graph, a coefficient table and a formula alone cannot.
- Count the distinct images that survive this test. A picture may be integrated without a frame. Count repeated placements, crops of the same example, keys and recolourings once for the same explanation. A panel may contain zero or multiple pictures. The internal `subfigures` array, `supporting_views`, letters and proof crops inventory inspection regions. Never derive an inset count from their length. This convention concerns frameworks and leaves the paper's own panel numbering and ordinary multi-panel data figures intact.

For each central operation, consider both a relevant simulation example and a schematic of the action before settling on local notation. Compare the best viable pictures for the same question at placement size. Test a focused specimen or crop at its actual owner before rejecting a crowded results sheet. A rejected result does not rule out an illustration. If the object itself is abstract, check whether an example, its input or the transformation can still be illustrated accurately. Never invent measurements or insert artwork just to meet a quota.

Show actual picture previews separately from layout studies. State the number of simulation and schematic candidates, the number actually embedded and where. Exclude prompts, empty placeholders, whole-page drafts, failed calls and rejected pictures from the final count. A single picture against a text-only alternative is an inclusion test. It supplies no comparison between pictures. If a requested comparison or placement is missing, report it as incomplete, identify the missing evidence or failed test and keep useful layout work under its own heading.

## Existing results in a framework

Apply [inset selection](inset-selection.md) before ranking assets. Decide between an [original drawing and an existing visual](subject-view.md) independently for each needed detail. Search the results, appendices and source exports for features that perform the designed task. Look inside panels and insets. A representative subject, initial condition or aligned comparison can be useful even if it never enters the computation as a tensor.

In matched paths reuse the very same initial condition where appropriate and place corresponding outputs at their own endpoints. A representative specimen may have equally valid substitutes. Test the loss of its visual role, not uniqueness. Keep design roadmaps free of outcomes.

Use the smallest self-contained extract. A finished panel can be direct evidence of the displayed result even if its raw arrays are unavailable. Preserve the relevant axes, key, units, uncertainty, orientation, aspect and comparison partners. Record the source version, figure and crop, condition, and any missing calibration. Limit claims to what is shown. Use the original data for a new measurement or replot. Never regenerate result pixels as illustrations.

Place the panel by its producing or consuming stage. If a derived observation serves a visible role, identify the conversion and connect it visually to its source. Keep validation targets out of inference and feedback unless the implementation actually consumes them. Use the [supporting view fields](panel-content.md#supporting-views) with its actual scientific kind, source in inputs, direct or derived basis and locator. Check the parent link and legibility against the original at print size. For [blind drawing](blind-drawing.md) use screened result panels only.

For an existing raster result use a lossless PNG of the selected region. Add one entry to top-level `result_images` per placement, including a separately placed key. For example, `{"view":"output","file":"inputs/field.png","role":"field","extent":"whole","locator":"Fig. 4b, predicted velocity, final step"}`. List the file in the view's sources and plan.inputs. The registered evidence view needs a direct or derived basis. The PDF check matches the native pixels, alpha, orientation, aspect and crop bounds. The reader still verifies source identity, key, clipping, and the legibility of any raster labels. Keep project evidence separate from plan.illustrations and style references.

For architectures, methods and mechanisms fill [content.contributions](contributions.md) before layout. Check what would be lost at each level, including internal scientific structure. A recognisable output does not settle the mechanism.

## Inventory, select, draw

Apply [the medium rules](illustration-workflow.md) to each view and inset. In a roadmap consider the categories below but leave all outcome views unused.

Apply the [supporting view decision](panel-content.md#supporting-views) for every family, including an inset integrated in a single larger stage. A small object can be indispensable to its parent even when there is no reason to make a dedicated results figure. Check for missing opportunities before layout and during independent review.

For a scalar mapped over control parameters use kind `response_surface`. Supply
`quantity`, `condition`, `mapping` and `provenance` as for a field. Describe the
sampled axes, unavailable regions and any linked cut. Mark the separate `field`
inventory entry unused when no physical field is shown. For a map linked to a
curve follow [combined results](combined-results.md). Reserve the C01 layout
for an actual signal linked to spatial snapshots.

1. Consider **a compact algorithm diagram**. Find an actual object before and after the discriminating operation, such as a valid expansion and a rejected one, a stencil, network branch, sensor fusion or optimizer update. Expose direction and shared state. Verify the algorithm against source or frozen outputs. Label schematic omissions. Do not invent steps for symmetry.
2. Consider **a simulation or measurement field**. Search project archives for the raw plane, volume, surface samples or measured map. Establish the variable, stage, validation status and whether it is a model input, model output, reconstruction, training evidence or independent reference. Verify case identity, time, frame, normalization, clipping, solid masks and geometry. Render vector contours from source arrays. Provide a shared key for matched panels, and a sign or pattern cue in grey. Record unknowns. Do not hand-paint a field or imply a result from an illustrative reference. Keep contextual evidence outside inference arrows.
3. Consider **a paired result or design comparison**. Trace the selection rule and match baseline and candidate to distinct evidence records, including when stored together. Distinguish measured, computed and predicted performance. Confirm operating condition, protocol, geometry alignment, denominator and averaging window. Use identical scales and camera. An independent benchmark must not be called the initial iterate. Show costs, reversals and failure cases when relevant. A field snapshot alone cannot establish an efficiency gain. Use a shape overlay, matched traces, paired distributions or a compact normalized comparison. Bars start at zero. Put exact source values and conditions in a companion record if the architecture is symbolic. Retain axes, uncertainty and quantitative labels in standalone results where needed.
4. Add any better view the question calls for, such as a mesh, trajectory, geometry, physical constraint, residual, uncertainty or failed case. Remove anything that adds no testable information. If evidence is missing, record the gap. A supported alternative cannot fulfil a request for a missing result.

Size the subject first. Keep space that separates groups or preserves physical scale. Name each view by its object. Distinguish inference, optimization and independent verification through grouping and labels. Draw causal arrows only when supported. Avoid headings on every small object. At placement size, remove labels and review in grey, then restore labels. Can one recover the main transformation, distinguish context from input and tell which result changed? Check the smallest meaningful feature. If cramped, simplify or separate a supporting result.

## Panel tests

Use these decisions before committing to a grid. Put the concrete visual prediction and the likeliest misreading in the existing encoding and test fields.

1. **Subject.** Identify the real object and the relation that matters. Replace a generic wing badge with the actual planform, section or loading. For a transition check, station ticks locate samples. Only a trace or measured comparison can show recovery. If data are unavailable, show the supported setup and state the limit in the caption.
2. **View.** Compare two plausible views of the difficult feature. A perspective view can establish location while a registered section reveals a small angle. Keep one if it does both. Magnify the region with a locator, common scale and datum. Never distort the physics to make a difference visible.
3. **Focus.** Put visual weight on the feature that carries the argument. Soften context by removing redundant detail. If swapping two panel bodies under their titles changes nothing, reselect the evidence or combine the views.
4. **Continuity.** Reuse case identity across the selection, measurement and comparison. For example, keep circle and diamond at the same two conditions across scales. Keep identification separate from quantity. An outline or centre mark must preserve an area encoding. Distinguish a diagnostic, a target and an observation.
5. **Fit.** Set widths from the smallest necessary feature at print size. Align frame edges, related plot baselines and key anchors. Inspect empty areas inside frames. Crop dead ends, move a key or trade width between neighbours before reducing type. Preserve physical aspect and axis range. A prominent overview or terminal comparison can span columns.
6. **Proof.** After the blind read, inspect proof/panel-proof.pdf at actual size. Each page pairs the placed colour view with the same crop in grey without live text. Name the surviving feature, trace it into the next panel and check the strongest false reading against the labelled view. The grey view tests marks, never substitutes for units or colour keys. Inspect whole-page continuity separately. Record the observation in visual_check. Fix failed views at source, then regenerate the packet.

## Workflow interface

Add a top-level subfigures array to plan.json. The three candidate kinds algorithm, field and comparison each need a decision even for a one-view figure. Additional kinds and multiple views of a kind are welcome. Use a key starting with a lowercase letter followed by lowercase letters, digits, underscores or hyphens. Omit inapplicable views with `use:false` and a specific `reason`.

For each use=true decision include key, kind, reason, question, role, encoding, test, sources (nonempty list of staged plan.inputs paths), relations (nonempty list of relation keys), and crop (left, top, right, bottom in page fractions, top-left origin). For algorithm add operation. For field add quantity, condition, mapping, provenance. For comparison add baseline, candidate, baseline_source, candidate_source, control, metric, limit. Both source paths must appear in sources. When sharing a file specify row identities in baseline and candidate. Provide specific explanations in all string fields.

Proof generates proof/view-KEY.png from the master for every included view and binds them to the review packet. Check their contents and the whole page. For each enabled view with an inset_id, verify the picture in the actual master, name its location and feature in inset_check, and return the matching inset_id only when verified. After blind reading where applicable, the independent reviewer checks inclusion and omissions against the task, follows each view to actual staged data and tests its most dangerous alternative reading. Reject unproven comparisons, missing controls, invented fields or a model path contradicted by its data. In the verdict figure row add gates.subfigures=true only if supported, selection_check explaining the choices and a subfigures object keyed by every included key. Each row requires source_check, visual_check and boolean faithful. A file digest proves identity only. Visual and scientific judgments remain independent.

## Audience and notation

For the user's paper figures prefer a physical noun over computing shorthand. For example, choose reference airfoil, original section, unmodified wing or comparison method according to provenance. A reference need not be the initial state. Preserve an established technical term such as a structural foundation or a named model family when that is the exact subject. Check all diagram labels, keys and captions. Expand necessary abbreviations in the caption.

For architecture, method sketches and conceptual overviews, prefer compact names and visible physical objects. Omit numerical examples, case identifiers, dimensions of networks, detailed algebra, expanded equations, fractions and formula-like axis labels. Put their definitions and exact values in methods or supporting data. Isolated signs on a pressure field and concise variable labels can clarify meaning. Show ratios by a named derived quantity and the connection to its inputs. Where outcomes are allowed, show a real field or quantitative comparison in its own calibrated view. Move scorecards, event tallies and performance verdicts to results. Apply the [stage and results checks](design.md#stage-frames-and-results) to each explanatory figure after freezing the initial reading, including marks without digits. For standalone quantitative evidence preserve units, ticks, uncertainties and necessary indices. For a derivation or explicitly requested equation, explain the exception.

For each new subfigures plan set lettering to an object with strings audience and rationale and mode plain or quantitative. Use plain for conceptual views. Proof scans the live figure for digits and common equation operators in plain mode and flags possible jargon across both the figure and caption in all modes. Record any warranted usage under lettering.term_reason. Check proof/lettering.json. It cannot detect a fraction drawn with paths or tell whether the vocabulary makes sense. In the verdict row include gates.lettering and a lettering_check string addressing visual formulas, incidental values and domain vocabulary. Look at the slide, too. Never convert letters to outlines to evade these checks.

## Reproduce a partial result

For a newly locked architecture (also mixed with architecture primary) supply either `extent` set to `whole` for the complete staged export, or `crop_record` for every excerpt, including a separately placed colour key. For other families a declared crop uses the same verification. A plan view's normalized crop locates it on the final page. Source pixel bounds locate an excerpt in the original PNG. Never substitute one for the other.

Stage the released full result under inputs with canonical relative paths. The extractor accepts static 8-bit-per-channel PNG only. Preserve higher bit-depth results separately and document any calibrated display export. Do not reduce source precision silently. For a PDF use a native export or lossless rendered page at recorded resolution, with page and version in the locator. Work at native aspect. For example, from the skill directory run

```sh
python3 -B scripts/result_crop.py JOB inputs/sheet.png inputs/detail.png 92 150 618 420 --locator 'Fig. 4b, lower left, step 8' --context 'Reference displacement in mm. Preserve axes and common key with paired case.'
```

Bounds are left, top, right, bottom in integer pixels from the top left, right and bottom excluded. Add the printed fields to the result_images entry with view and role. Register parent, crop and JSON record in plan.inputs, include the crop in view.sources. Keep the exact locator. The lock checks hashes and decoded samples against the recorded rectangle. The existing placement check then compares the PDF to the crop. Neither proves the declared whole export, context or source identity. Check these independently. For an earlier job preserve the original lock. Migrate only in a working copy and recheck before release.

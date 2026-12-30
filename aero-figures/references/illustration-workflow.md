# Choose the medium by what the reader sees

For framework pictures apply [inset selection](inset-selection.md) before comparing media. Use the existing question, cue, reason and removal check to record the decision. For excerpts follow [source cropping](subfigures.md#reproduce-a-partial-result).

This page governs **final assets**. For a project framework use the two [studio studies](framework-studio.md#how-to-execute) as the whole composition comparison. For other new explanatory work use the [whole concept](concept-workflow.md). Create local pictorial assets separately and inspect them before assembly. Never place pixels from a whole concept.

Start with the subject at print size. Inspect a matching journal figure and caption as a style precedent only when permitted and relevant. A closed code-and-results task excludes this step. Compare the **visible subject** with its surroundings, including blank margins inside the asset. Choose a viewpoint that exposes the decisive relationship. Fit the frame to the subject, enlarge the useful detail or reflow a sparse row before adding labels. Preserve physical aspect, shared scales and meaningful separation.

An appropriate page precedent guides composition. It never sets the order of asset creation. Use [the subject decision](subject-view.md) to choose how to show the action. The routes below are alternatives.

## Classify each view once

For roadmap, architecture, mechanism, method and mixed figures led by one of them, set `figure_form.panel_choices[key].depiction.basis` for each enabled view, including insets. A short attached criterion can use `supported_by`. Use separate view keys and crops for illustration and evidence even in the same stage. Apply the same rule to explanatory insets in results. Roadmaps exclude outcomes, including sample traces, fields and winners.

| Basis | Permitted content |
|---|---|
| `schematic` | Any illustrated subject, including geometry, equipment, scenes, networks and algorithm sketches. Never draw or trace it with Python, other code or procedural shapes. Coordinates, CAD, model code and real data guide verification. They do not change the medium. |
| `formal` | Source-defined mathematical or logical notation. Typeset the actual structure using live symbols, aligned cells, node labels, branches and links. See below. |
| `relation` | Layout only. Live labels, frames and connectors showing an actual handoff. A diagram of the object itself belongs under `schematic`. |
| `direct` / `derived` | Separate quantitative evidence only. Plot recorded samples, real fields or exported meshes directly, or document the calculation from actual inputs. Name `quantity` on the view or depiction, bind the project's `panel_choices[key].source` and give its exact `depiction.locator`. Preserve units, calibration and uncertainty where applicable. |

Use `subfigures[].kind` for the actual object. For example, a tunnel sketch uses `setup`, an exported grid uses `mesh`. Reserve `domain` for quantitative evidence. Independent measured `geometry` also needs calibration in `depiction.scale`. Keep a comparison record separate from its illustrated subjects. A quantitative comparison outside a roadmap must bind both baseline_source and candidate_source.

For [existing project result panels](subfigures.md#existing-results-in-a-framework) register native PNGs in `result_images`. These are scientific evidence. The following illustration rules apply only to schematic placements.

## Exact notation

For an abstract structure determined by a definition, use `depiction.basis = formal` with subfigure kind algorithm, matrix, graph, operator, notation, mapping or equation. Use panel choice kind operation, mapping, configuration or other. In depiction include the usual locator, construction and limit, plus `rule` (what fixes the entries, incidence, ordering or grouping), `probe` (a concrete check that could detect an error) and `symbols` (at least two distinct standalone alphanumeric labels readable in the PDF crop). For an internal view also give encoding, mark and swap in depiction per [contributions](contributions.md). Verify the actual operation in the project and include its source. Use compact notation beside its parent. Inspect a comparable visual precedent for readability.

Live vector typesetting can encode exact matrices, circuits, transformations and computational graphs, including the dependencies inside a model. Position, adjacency and repeated symbols should carry meaning. Check the weakest link, sign, index, parameter tie or permutation by hand. Use symbolic values when only the rule is known. Do not invent weights or stages. A sequence of generic named boxes or an isolated equation restating the title fails this test. A pictorial rendering, physical object or stylized neural illustration still requires a schematic asset. Keep observations calibrated in a separate data view.

## Supply the illustration before plan lock

For each `schematic` placement add a `plan.illustrations[]` record with `view` equal to its key, `file`, `verify` and exactly one of these `tool` values. In `verify` name the visible landmark and the false reading it rules out.

1. **`journal` for eligible reuse.** Choose it when the actual insert already expresses the planned subject and action. Follow [component staging](components.md) for the native extract, source metadata and credit. Keep study-only examples out of the artwork.
2. **Original ImageGen illustration.** Use this for a new project-specific explanation. Follow the installed imagegen skill. Generate the local asset from a text brief based on actual project facts, without an image reference. In the illustration record set `tool` to `ImageGen`, `generation` to `project`, and `project_source` to the same staged scientific source used by the view and its panel choice. Name its exact passage in depiction.locator. Leave reference absent. Save the actual text brief in `prompt` and the approved PNG in `file`. A precedent for layout does not become an image input.
3. **ImageGen adaptation.** When transferring a permitted visual reference, set `reference` to its exact plan.references file, inspect the actual image and pass it to ImageGen via referenced_image_paths. Keep the prompt and approved asset as above. Do not give it withheld or unscreened material.

For both generation routes ask for the local subject alone. Give the scientific question, features that must remain fixed, the visible contrast or change, viewpoint, crop and exclusions. Keep a consistent drawing vocabulary across assets. Use neutral unlettered surfaces where live overlays carry exact details. Verify the rendered asset against the source before placing it. Correct inaccurate assets. Disclose an essential unresolved view if correction fails. A plausible look cannot establish scientific fidelity.

Specify viewpoint, fixed landmarks, intended change, exclusions and placement aspect. Ask for a recognizable subject filling the useful area, white ground, black contours and saturated dark distinctions. Keep lettering, frames and process arrows in the layout. Exclude invented results, equipment and decorative effects. If an original or generation is unavailable, report the gap and continue independent work.

## Place and verify

Keep accepted files and their prompt or source record in `plan.inputs`. Keep the project's scientific evidence in the view's `sources` separately. Assemble saved assets at native aspect with live type. Rebuild the layout and quantitative layers from those files. Illustrations need no repeat generation or pixel-perfect sharpness. For a PDF, use the native component placement helper or a single proportional image placement inside the designated crop. Keep overlay text and guides editable. A file match confirms placement only. The reviewer must inspect the actual source and verify the provenance.

Compare with the original at equal width. Check orientation, contact, grouping, continuity and what draws the eye first. Correct misleading or undersized subjects at source. A label cannot repair a wrong view. Identify schematic and AI-assisted material in the caption or delivery as applicable.

## Worked mathematical illustrations

A small plot of an analytic example may serve as an explanatory picture if the action and its consequence remain visible with the words hidden. For example, contrast two transformations of the same input with aligned positions. Choose a case in which they visibly disagree. Show the active region and the result. Label the construction as analytic. Verify coordinates, signs, common scales and any bound independently. Check partial occlusion at final size, including one trace covering another. A symbol grid, table, formula, connection or limit on its own never qualifies.

Use a formal operator, mapping or algorithm with the usual exact-source checks. In the candidate inset record use kind `schematic` on route `exact` and add distinct `initial`, `action`, `consequence` and `rival` descriptions. If selected, bind its ID in both `depiction.worked_example` and the view's `inset_id`. On final review locate the visible transformation in `inset_check`. Independently recompute the example and check its plotted marks against the rival in `example_check`. Reject a token plot, an outcome that could belong to either rule, or arithmetic unsupported by the geometry.

Report such illustrations separately from generated artwork and real results. Keep schematic assets under the original illustration rules. Never use this option to trace an object or bypass a physical illustration. It does not change the renderer or allow unregistered silhouettes.

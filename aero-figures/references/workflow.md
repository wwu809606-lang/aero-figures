# Publication workflow

For new explanatory designs [invent and compare views](view-options.md) before committing to the layout. Test the strongest missing detail even when using exact notation or an existing subject.

For explanatory production start [the concept workflow](concept-workflow.md). JOB/concept is private. Keep it with the author job for verification. The plan lock binds record.json, which binds each draft and prompt. Give reviewers the sanctioned evidence only.

Use [the short style lookup](style-library.md) once. The plan lock writes proof/styles.json and reference previews. Inspect only matching sources, unresolved gaps and held-out exclusions. Use a separate work copy after a skill update and retain earlier packets with their issuing version.

For study and explanatory plans, select content using [scientific-content.md](scientific-content.md) before the form. Check the decisive view against the project record. A contrast-enabled proof requires a second frozen reading before disclosing evidence. Retain original skill versions with previous reviews.

First follow [project-first.md](project-first.md) for project figures. For a roadmap validate the study structure before design review. Retain pre-update review packets with the skill version that issued them. Changing the study structure requires a new plan and independent reading.

Read [subfigures.md](subfigures.md) before planning and reviewing. Inventory real scientific views, including a simple algorithm, a simulation or measurement field, paired results and other relevant objects. Record the decisions in plan.subfigures for all new R2, A2, P2, F1 and mixed diagrams. Select by scientific need. Inspect each evidence crop and require an independent per-view verdict.

For a framework, follow [layout tests](framework-design.md#framework-layout-tests) before locking a plan. If rendered alternatives are requested, register the unselected PDFs in both `inputs` and `layout_trials`. Proof records composition cues for the existing visual reader.

Each job lives outside the skill in its own folder. For every new drawing or redraw in every family, deliver a title-free publication PDF and a standalone editable, title-free PowerPoint with the same ID. Keep one figure per job. Leave historical jobs and their issuing skill versions intact. These steps create evidence in that folder. Run the commands below with TOOL set to the absolute path to this skill's scripts/workflow.py. Do not wait for the user to do routine checks. If the user requests an audit only, examine the existing version without redrawing it. Log gaps honestly. Never backdate a plan.

For architecture, method and mechanism plans first decide [content.subject_view](subject-view.md). Before locking a new plan apply [supporting views](panel-content.md#supporting-views). Use panel_content.py FAMILY --plan JOB. An existing historical proof can still be read with its original plan. Apply the new inventory on a substantive revision.

Keep paper exemplars under references/. Register native PNG [result panels](subfigures.md#existing-results-in-a-framework) in result_images with their evidence view and exact source locator. For each illustrated view keep the illustration, prompt and source sidecar separate from all project evidence fields. A registered original must match the selected view and candidate exactly. A journal insert cannot serve as a comparison or a direct or derived observation. For near-identical enabled crops document the shared physical view once in top-level shared_crops, a list of objects with views (distinct view keys) and reason. Each shared crop receives a separate registration check.

## Layout at publication size

Use a final-size canvas. At 89 mm prefer stacked pairs with aligned axes, or a single main view and a local detail. At 178 mm keep the comparison partners closer than unrelated panels. Reserve space for the longest negative tick, rotated units, panel letters and scales. Share tick labels only on genuinely aligned axes with matching limits and transforms.

Read `proof/layout.json` from the integrated proof. For a draft only, inspect separately. Inspect its `spacing` measurements using [colour-space.md](colour-space.md), then check the actual visual grouping at the same width as the selected paper original. Locations are [left, top, right, bottom] in PDF points from the top left. Each ID groups one text pair or one label and rule direction. Inspect the whole label and all neighbouring rules at original and enlarged size. Resolve conflicts by increasing gutter space, aligning labels, relocating keys or breaking a guide behind a label where the crossing carries no data. Preserve coordinates, scales and observations. Review the grey proof at the intended size after every change.

For optional Matplotlib annotation placement, stage [place_note.py](../scripts/place_note.py) in inputs. On an Agg canvas with final transforms call `place_note(ax, label, [(0.94,0.78),(0.4,0.27)], avoid=[limit_line, previous_note], ha="right")`. Supply the actual obstacles, including data regions that must stay visible. It tries only the listed axes fractions. A long curve's bounding box may cover the entire axes. If none fits, reserve a margin. Always inspect the exported PDF because font extents and renderer positions can change.

For colour-dependent marks, run `python3 scripts/contrast_check.py --cmap RdBu_r --signed` from the skill for a symmetric signed example. For nonuniform scales supply actual sampled colours and values, e.g. `--colors '#2166ac' '#f7f7f7' '#b2182b' --levels -2 0 2 --signed`. For strokes use `--marks '#2166ac' '#b2182b' --background white`. This is a swatch warning (default gap 10 of 255 grey levels). Preserve scientific colour mappings. Confirm that sign labels, contours, symbols or patterns survive at print size including on the actual background.

After moving a legend or a colour scale, follow the most important physical relationship in the label-free rendering. Verify that the key has not cut across it or displaced its origin. For a shared plane, restore a datum, aligned section or line of registration when the objects look unrelated. Check that any new line stops at the intended point and is distinct from a streamline.

The scanner flags overlapping glyph boxes across text spans and intersections with long axis-aligned strokes or isolated oblique segments. It can miss compound paths, short leaders and curves. It cannot certify absence of collisions. Dashes, grid backgrounds and text whitespace can cause alerts. Verify the visible marks. Never alter an accepted figure because a historical scan raises a warning. Revisions require a fresh review.

## 1. Question and evidence, before drawing
Read the data and method first. Name the question, the observations that would answer it, the strongest misleading reading, and the publication placement. Pick the figure family by what needs explaining. Record the user’s requested reading first. For quantitative plans preserve the original scientific task in inputs/reviewer-brief.txt or the existing inputs/task.txt. Use a short, permitted description in a blind trial. Follow [the comparison test](composition.md#choose-the-main-comparison). The plan command prints relevant reading questions and the review packet carries them into the second stage. Use the applicable questions only, without adding panels for the checklist. Read [roadmap.md](roadmap.md) for research routes, even when the example is a system architecture. A method shown alongside a result is still a method. If the available evidence only supports a comparison table, recommend that format and explicitly mark the architecture request unmet. Do not invent internal steps.
Inspect actual same-task paper figures and their captions. The local library is optional. Search by the operation or comparison using the figure caption and the paper title, then look at the actual page. State what each exemplar makes visible, what can transfer and what would mislead here. A similar arrow layout alone is insufficient. Where no close example exists, explicitly limit the style claim and keep the output as a draft pending comparison.

## 2. Plan the visual evidence
Apply [composition.md](composition.md) to the same evidence before choosing a style. Use layout to name the decisive mark, alternative to describe the competing view and its specific loss, and a relation test to state how to check the mark independently. Choose the simplest graphic that lets a reader answer the question. Compare it with another plausible layout, and state why that alternative loses information. For each essential relation name its source, input, operation, output and the actual mark that will show it. Include a concrete failure test. See design.md, and for mechanisms, architectures or methods always read mechanisms.md. Save plan.json. For a purely analytic example include the sourced definition under inputs/. For a multipage PDF provide the one-based page number as page in the reference entry. For roadmap, architecture, mechanism, method and mixed plans, include a style object. An example for a method follows. Use the selected code even when you must adapt the subject, and name the adaptation. For mixed plans identify the primary family in style.primary and list any additional roles in style.application and the associated relations. A current user override of a code must be recorded as style.override with the instruction and reason. Avoid silent substitutions. Record a staged reference file, the composition to transfer and a specific test. Use the same file in roadmap.reference when applicable.
   
The format below illustrates a method. Use meaningful identifiers and as many essential relations as the question needs.
```json
{
  "id": "F11",
  "pptx": true,
  "family": "method",
  "width_mm": 178,
  "style": {
    "code": "F1",
    "reference": "references/reference.pdf",
    "application": "Place the measured input, resampling stencil and output trace on one reading path",
    "test": "Can the reader locate the relevant source samples and the matching output point?"
  },
  "question": "Which operation changes the result?",
  "risk": "Two different domains could be mistaken for the same samples.",
  "layout": "Aligned views with the same coordinates.",
  "alternative": "A single end plot hides the intermediate samples.",
  "inputs": [
    "inputs/data.csv"
  ],
  "references": [
    {
      "file": "references/reference.pdf",
      "cite": "Journal, article, figure",
      "match": "Which visual task matches",
      "difference": "What differs"
    }
  ],
  "relations": [
    {
      "key": "transfer",
      "input": "Observed values",
      "operation": "Averaging rule",
      "output": "Sampled values",
      "mark": "Corresponding sample locations and the weighted stencil",
      "test": "Can the source neighbours and target be traced?"
    }
  ],
  "lettering": {
    "mode": "plain",
    "audience": "Experimental aerodynamicists",
    "rationale": "Show resampling locations and the transfer, with exact weights in methods."
  },
  "subfigures": [
    {
      "kind": "algorithm",
      "key": "stencil",
      "use": true,
      "reason": "Locations determine the resampling weights.",
      "question": "Which neighbours contribute?",
      "role": "Resampling step",
      "encoding": "Markers linked to the new sample at their physical positions.",
      "test": "Does the geometry rule out a nearest point copy?",
      "operation": "Weighted average of neighbouring samples.",
      "crop": [
        0,
        0,
        1,
        1
      ],
      "relations": [
        "transfer"
      ],
      "sources": [
        "inputs/data.csv"
      ]
    },
    {
      "kind": "field",
      "key": "plane",
      "use": false,
      "reason": "Only discrete measurements on a line are available."
    },
    {
      "kind": "comparison",
      "key": "optimization",
      "use": false,
      "reason": "The question concerns resampling within one acquisition. There is no design search."
    }
  ]
}
```
Use relative paths under the job and local copies of the reference pages for internal study. Do not include papers in deliverables for redistribution. Allowed families are roadmap, method, architecture, mechanism, plot, statistics, mesh, field and mixed. For mixed results use [results.md](results.md) and a quantitative style.primary. For explanatory mixtures use the dominant explanatory family. For selected result styles provide the aspects listed in results.md, including on single-family figures. Specify own scoped edits under layout and risk. Fill [panel choices](panel-content.md) and run `python3 "$(dirname "$TOOL")/panel_content.py" FAMILY --plan .` using the intended family from the request. For roadmaps the extra plan fields and blind read in roadmap.md are required. Use the same target at acceptance. Set `"pptx": true` for all families, including single plots, fields, meshes and statistics. Missing or false values block production. Use registered PNGs for picture placements. Inspect the generated reference proof. It is an aid to inspection, not proof that the reference fits.

## 3. Draw structure, then style
Place the approved subject at its natural aspect and confirm the decisive relationship before sizing frames. Apply [presentation](engineering-presentation.md). Proof includes inspection. Use `python3 "$TOOL" inspect ID.pdf` only when diagnosing a draft.

## 4. Prepare a reproducible candidate
For explanatory art, first use [the illustration workflow](illustration-workflow.md). Store accepted images and prompts in inputs/. Rebuilds assemble those files locally without contacting a generator. Use draw.py only to place saved assets, typeset and plot actual quantitative evidence from inputs/. Allow source-defined formal typesetting per illustration-workflow.md. Never script pictorial subjects. Keep the overall title and figure number off both canvases. Put the caption in `caption.txt`. Retain necessary frame headings, panel letters, scale labels, legends and units.

Have `draw.py` generate these three files together at the job root from the same layout and data on every run, including the isolated rebuild.

- `ID.pdf` is the one-page publication master.
- `ID.pptx` contains one editable slide. Keep labels as live text, shapes and connections as native objects, charts editable with their data and each approved PNG separately selectable. Never flatten the whole figure or substitute a screenshot.
- `editability.json` beside the PPTX contains a list with exactly one record. This example describes two live labels and three native geometries.

```json
[{"no_title":true,"images":[],"labels":["Inlet","Outlet"],"native":3,"charts":0}]
```

Declare the intended objects from the drawing specification. In `images` list the lowercase SHA-256 of the exact original embedded PNG bytes for each registered illustration and result image placement, including repeats. In `labels` list the full plain text of each labelled shape, combining its runs and using `\n` for line and paragraph breaks. Repeat identical labels for distinct shapes. Exclude chart-internal text. A slide with only a native chart can have empty `labels` and zero `native` with a positive `charts` minimum. Use nonnegative integers for the minimum number of non-text native geometry objects (`native`) and editable charts (`charts`). Use zero only where that class is absent. Generate deterministic JSON. The workflow checks the actual slide and its independently rebuilt copy with `figure_pptx.check`, verifies the registered image hashes and compares all `ppt/` parts and the exact manifest bytes. Outer ZIP timestamps may vary.

Export the actual standalone PowerPoint to `proof/slide.pdf` at publication size. Re-export after every slide change. Inspect the current slide, its export and the master side by side for identical scientific content, placement and absence of an overall title. A hash binds the supplied files but cannot establish how an export was made or identify every free-text heading.

Use only relative paths and include required helpers under inputs/ or in draw.py. This skill's aero_style.py is supplied to the isolated Python process by PYTHONPATH. For another toolchain use a Python launcher to invoke the real authoring tool locally and include the editable originals under inputs/. No network requests or new simulation. Only run trusted project drawing code. Stage the exporter and any source templates under `inputs/`. Rebuild the three outputs without access to the previous outputs. Include caption.txt in English. Run `python3 "$TOOL" proof .` to audit the actual PDF, rebuild from staged files in an empty directory, check rendered content, generate proofs and freeze the review packet. Rebuilds must use the final font family and page size. Any difference needs resolution before review. This is a reproducibility check, not sandboxing.

## 5. Independent review and revision

Verify the frozen PDF, editable PowerPoint, `editability.json`, slide export, preview, audits and rebuild record together. The independent scientific reviewer must inspect the actual editable objects and both renderings and include the current `pptx_sha256` alongside the PDF `sha256` in the figure row. Reject a figure title in either format, missing native objects, altered evidence or an export from another slide. Release only the exact reviewed files. Acceptance reruns the checker on the submitted slide. A changed slide, manifest or checker requires a fresh proof and review. Use `workflow.py revise` to archive a rejected candidate with its sidecar before editing.

Follow [review-cycle.md](review-cycle.md) and [referee.md](referee.md) after the author has checked the candidate. Use the same target as the original request. For every figure the drawing agent coordinates anonymous reading, independent evidence checks, repairs and re-review through final acceptance. Explanatory jobs also require [a separate visual reviewer](visual-review.md) on an isolated copy with the matched originals in `proof/comparison.pdf`. Keep this comparison out of the scientific reader’s blind stages. Preserve both verdicts and report the preceding revisions with the remaining gaps. Reviewers never edit artwork. Preserve older packets with the exact skill version that issued them. After a rules change use fresh proof and review for any new claim of acceptance.

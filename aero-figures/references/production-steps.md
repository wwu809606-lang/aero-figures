# Production steps

For project frameworks the [studio workflow](framework-studio.md#how-to-execute) covers composition, proofs and release. Use the expanded process below for other families or an explicit full concept study.

For new explanatory designs [invent and compare views](view-options.md) before committing to the layout. Test the strongest missing detail even when using exact notation or an existing subject.

For explanatory work run [the production team and whole ImageGen concept](concept-workflow.md) before any final asset or plan lock. The first two steps below include that work. Preserve user restrictions, blind boundaries and scope.

## Required workflow for new or revised figures

When asked to select styles, show comparable originals grouped by purpose before drawing. Let the user choose layout, colour and individual details independently, and wait when they reserve the choice. The user has chosen four default explanatory compositions and the separate quantitative references above. Apply them without asking again. Read [selection.md](selection.md) for the matching visual test, anchors, and justified adaptations.
- **R2 · roadmap** — named evidence panels without serial numbers spanning the full study, from research problem to validation or proposed test.
- **A2 · architecture** — start with [framework design](framework-design.md) and the [source check](contributions.md) and then read [hierarchy.md](hierarchy.md). Frame each distinct subsystem. Use open grouping for a single undivided object, paired enclosures for nested ownership and adapted grouping for other structures. Respect the requested original. Decide if any real field belongs to inference, reconstruction or physical context. Check [existing result panels](subfigures.md#existing-results-in-a-framework) before layout. Keep incidental run details in supporting evidence.
- **P2 · mechanism** — anchor the explanation in the flow physics on the relevant geometry. For non-flow mechanisms use the relevant physical or mathematical objects. Never invent vortices.
- **F1 · method** — follow actual data through an inspectable model or operator to an observable output.

Use [mesh and domain guidance](mesh-views.md) for true spatial measurements or grid evidence. A qualitative boundary illustration inside an explanatory page uses `setup` and the approved illustration route.

For mixed figures choose the primary task and name the relevant subpanels. User instructions for the current task take precedence. Keep unrelated plots, fields, mesh views and narrowly requested edits in scope. Respect explicit colour references within their stated scope. Keep data scales independent of grouping colours.

Classify the intended reading from the user's latest wording **before** choosing examples. A technical roadmap follows work products between research stages. An architecture follows interacting subsystems. A mechanism explains a transformation. A result compares observations. "Roadmap", "技术路线图" or a request to show the overall research route selects [roadmap.md](roadmap.md) and the `roadmap` family. Preserve any requested architecture as a subordinate detail or a separate figure. For a schedule with actual dates preserve the time axis. Never invent a timeline. When a reference suggests a different family, use it for the requested visual features and obtain a same-family reference for structure.

For new architectures, methods and mechanisms use [contribution selection](contributions.md) before deciding the main composition. Keep a whole-paper request broad, even if one step has an especially simple contrast.

## One production pass

From the skill root, set JOB to a dedicated directory outside the skill and FAMILY to the chosen family. Consult [the schema](workflow.md) only for the active fields. Keep the brief, evidence and the relevant caption excerpt. Reuse unchanged source extracts, reference reads and accepted assets within the project. Keep approved original illustrations and avoid repeating completed scans.

1. During retrieval, compare one study-level original with the intended reading. Find a closer example only for an unsupported relationship. A map or model can guide a local view without being an appropriate whole-page precedent. Respect blind exclusions. For illustration choices follow [artwork](illustration-workflow.md). Select an asset before freezing a slot. A stage title, boundary and arrow alone cannot stand in for an illustrated object.
2. After any applicable whole concept critique, apply the [accuracy tests](visual-accuracy.md) before keeping a view and again at final size. Design the wordless view, generate original local subjects now or select matched existing views, and record [content.subject_view](subject-view.md). In one plan record [panel choices](panel-content.md), scientific relationships, sources, the distinguishing mark and its closest wrong reading. Set `review_families` for any missed secondary data role. For new explanatory work, run `python3 -B scripts/view_options.py init JOB` on the provisional plan. Build and review the local trials before locking. For explanatory designs with generated modules, prepare their independent inspection with `python3 -B scripts/concept.py modules JOB`. For diagnostics only, use `python3 -B scripts/concept.py check JOB`. For normal production `python3 -B scripts/panel_content.py FAMILY --plan JOB` once. Check only selected reference proofs and unresolved roles. This also locks the plan.
3. Assemble approved assets, exact data layers and typography in the job. After producing the candidate run `python3 -B scripts/workflow.py proof JOB` once. It includes inspection, rebuild, comparison generation and verification. Reserve standalone inspect and verify commands for diagnostics. Never regenerate an illustration for the rebuild.
4. Before dispatch, inspect the unlettered thumbnail, real-size weakest crop, flagged views in `proof/layout.json` and equal-width comparison. Compare the space that the actual subjects occupy. Remove avoidable space inside an image, then inside its frame, then between stages. Preserve scale, line clearance and common datums. Adjust the page height instead of stretching a subject. Fix visible defects before reviewing. Keep formative critique separate from the two final verdicts.
5. Use [one independent review cycle](review-cycle.md). A pass needs all applicable tests, both independent decisions for explanatory work, and `python3 -B scripts/workflow.py accept JOB --target FAMILY`. Report any unaccepted work as such. Supply the exact master, assets, editable layout, data or precise source references, rebuild command, caption, comparisons and reviews. Disclose generated illustrations, adaptations, scope, significant repairs and remaining gaps. Respect image rights.

## Learning from a series

When diagnosing recurring problems, compare a failed operation across projects and find a counterexample where the same visual device helps. Use [the portfolio review](portfolio.md) for multiple editions, conflicting decisions and concentrated scores. Keep a figure change separate from a repair to its evidence or proof. Avoid inferring reader satisfaction from acceptance records.

Use [one editable master](editable.md) for the title-free PDF and standalone PPTX. Include original PNG placements as separate objects. Re-render the actual PowerPoint for proof. Never place the full figure on a slide as a picture.

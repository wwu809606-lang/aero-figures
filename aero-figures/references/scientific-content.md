# Scientific content before layout

Use this when a figure must explain a study, process, mechanism or system. Choose what a reader should be able to infer before choosing the panels. Work from the task and actual project evidence. A manuscript and a claim of novelty are optional. Preserve the user's scope, including a request for assessment only.

## 1. Recover the question that matters

Read the brief and find the smallest change in the science that would change the reader's answer. Keep all the easy parts true in both versions. A near alternative should share the same apparatus, methods, data availability, comparison and downstream checks where possible. Vary the disputed relationship. Both alternatives should have comparable specificity and similar words. Avoid a straw alternative that removes an entire branch, weakens quality control, or is contradicted by a name alone. The alternative is an interpretive test, never an invented experiment.

- For agency or collaboration, keep the tools and calculations fixed. Change who sees evidence, who has discretion, what is specified in advance, or who can authorize the next step. Trace a real instruction and its interpretation through a recorded decision to the object a downstream operation actually consumes. Separate a reusable instruction, its invocation, an engineer's prior constraint, the participant's decision, automated execution and independent review. A heading, avatar or row of tool names cannot establish those responsibilities. Do not claim an intervention improved performance without a suitable comparison.
- For a mechanism, hold the geometry and outcome fixed and change a driver, sign, allowable motion or causal path. For a method, keep input and output fixed and change where the transformation occurs or what is allowed to change. For architecture, change one signal's owner, visibility or destination. For an ordinary study design, the important distinction may be a reference condition or the order of two checks.
- For results, use the same reasoning inside the existing quantitative comparison and evidence checks. Preserve the observable, units and calibration. A standard scatter plot or familiar mesh view can be exactly right. Avoid introducing an actor, artificial novelty, an extra panel or a mandatory rival protocol for a simple measurement.

If the brief and evidence do not support the proposed distinction, identify the gap. Narrow a claim explicitly or choose a supported question within scope. Do not silently turn “how the agent uses the engineering procedure” into “how a solver is run”.

## 2. Spend space on the distinguishing object

Start from the records in [project-first.md](project-first.md). For the most consequential relation compare two feasible views of the same evidence. Trace a specimen, physical quantity, rule, control point or decision from origin to recipient. Identify exactly what differs, what must remain visible and what changes if the competing explanation is true. Prefer the view in which a reader can point to the difference. Assign space by the inference at risk. Collapse a familiar operation to a short attached label if its internals cannot change that inference. Keep essential context for scale, orientation and controls. Give other branches their own focus where they make independent claims.

| Evidence to inspect | A way to expose it | Test by changing one fact |
|---|---|---|
| Signed decision and actual handoff | Route a named input to its reviewer, show the rule applied there and the specific consumer of the authorized output | Move the authority while keeping the downstream calculations identical |
| Geometry frozen during mesh recovery | Match the section and station. Delineate the changed wall-normal spacing. Return the correction only to grid construction | Replace remeshing by redesign. The frozen geometry correspondence must break |
| Algorithm restricted to eligible samples | Delimit the editable or admitted subset on the same object as the complete pool | Move the restriction from shortlist selection to generation. The filter must move |
| Paired data or aligned flow fields | Keep the pairing key or a fixed physical reference, coordinate and scale | Permute pair membership, shift the plane or change calibration. The intended reading must change |

Select by function using [four annotated paper examples](panel-lessons.md). Inspect the actual original, caption and local argument when available. Record in the existing reference match and difference what is held fixed, which visible mark carries the distinction and where the analogy stops. Never treat the published arrangement as evidence for the project. Keep outcomes out of a roadmap even if the original includes them.

### Worked case: agent-assisted airfoil optimization

An optimization roadmap can show sample geometry, a surrogate, a swarm and paired CFD and still say nothing about the agent's scientific role. Hold all four fixed. Compare a study where the participant interprets model-use evidence with one where it simply runs an engineer's procedure. Inspect the mandate, the actual skill consulted, the signed scope decision, the registered protocol and the consumer of the rule. Identify which decision was left open. Do not credit an agent with inventing a verification requirement already in the task.

If supported, show an assessment record entering the participant's review along with the applicable rule. Show the permitted-use decision constraining downstream selection. Distinguish the automated proposal stream from the eligibility check that consumes those proposals. If screening occurs after the search, moving the constraint into the particle update changes the method. Use only the decision design in a roadmap. Do not print the verdict, the measured errors or an optimized shape. If the experiment measures a skill effect, show the actual matched intervention, including any change in prompts or available tools. An ordinary candidate-versus-reference comparison cannot establish such an effect.

If the task is specifically the matched verification design, spend the same space on separate case identities and their independent checks. A conventional two-row comparison may be sufficient. Do not force the agent story into that figure.

## 3. Design the actual subpanel

Recover the specimen or operation from [project evidence](engineering-fidelity.md). Classify the view using [the illustration workflow](illustration-workflow.md).

Describe the smallest informative operation before sizing the view. Identify the object, invariant, changed mark, receiving point and the false inference on deletion. Examples include a shared sample that splits at one port, a pair of unchanged wall locations and a local mesh edit, or two possible dispositions of the same submitted item. Compare the subject with its frame and enlarge the distinguishing feature first. Keep control logic and physical flow distinct. Avoid assigning unrelated variables to decorative shapes. If two alternatives differ only by wording, revisit the underlying evidence.

Two useful tests have different consequences. Cover a local detail to decide if it earns space. Change the essential scientific relation to decide whether the main design communicates the contribution. Standard diagrams are welcome wherever they answer the intended question. A supporting panel may remain identical under the main counterfactual. Apply the stronger test to the decisive view or linked views. A stand-alone cartoon of a solver or network can be expendable even when the algorithm itself is essential.

### Choose a view from a record

When the first idea is a generic symbol, look for the place where two plausible implementations diverge. Read the record immediately before and after that point. Try a view of the object itself and a view of the operation on it. Compare which one exposes the ambiguity with less annotation. Record the choice once in the existing plan.

- A model file supports topology, but the evaluation record may expose an unresolved error definition. If that ambiguity actually determined permitted use, keep the same error quantity and show the two candidate denominators attached to it at the review step. Label them as alternatives. A model topology is better when the issue is shared versus separate prediction heads. Trace a shared parameter or two independently trained heads accordingly.
- A distance threshold can act during generation or after search. Inspect the loop and the first consumer of the distance. For post-search screening show the proposal leaving the loop, the nearest training reference and the eligibility comparison before selection. If only a scalar metric is justified, use a common distance scale. A circle projected onto two coordinates can imply an unsupported metric or admissible region.
- To explain mesh repair, compare point identities in the two meshes. Locate the edit on the unchanged body, retain an unchanged neighbor as a reference and show the direction of motion. If the evidence contains only a textual instruction, show the prescribed operation schematically. Do not invent before-and-after cells.
- If a comparison survives permutation of the records but the research question does not, expose the matching variable. For repeated gusts, compare responses within each gust. For flow snapshots, verify the pairing event and physical time. Marginal distributions alone lose that information.

Keep the operation that best answers the question. Do not accumulate all of these details. A roadmap may use the design of a check or the input to it, without displaying its outcome.

## Planning record

For new roadmap, architecture, method, mechanism and corresponding mixed plans, fill top-level `content` before rendering. Use existing panel_choices for the object, anchor, visible mark, difference and deletion loss. Use the actual view key in focus. Keep the claim within the user's question. A claim can describe a planned check. For a cosmetic edit preserve the scientific content and previous scope. Where no interpretation is at issue, limit work to the requested edit using the applicable inspection checks. A quantitative job may opt in when it uses a subfigure inventory.

```json
{
  "claim": "The controller receives a filtered pressure signal while the logger receives the raw samples.",
  "rival": "The controller receives the raw pressure signal while the logger receives the filtered samples.",
  "shared": "Same pressure tap, filter, two receivers and control loop.",
  "limit": "Signal access only. No statement about stability.",
  "focus": {
    "ports": {
      "evidence": {"file":"inputs/wiring.txt","locator":"instrument configuration, receiver table","excerpt":"controller.input = filtered_pressure"},
      "instead":"A cutaway locates the tap but cannot distinguish the recipients of the two signals.",
      "change":"Move the branch carrying the filter from the controller inlet to the logger inlet."
    }
  }
}
```

Replace the example with real sources. Bind each passage to that enabled view and its staged inputs. A roadmap may reuse an existing roadmap.evidence.sources ID as the evidence value. Cite staged metadata or a transcribed locator for non-text sources. An excerpt establishes provenance only. Inspect the surrounding record. Keep working notes off the figure.

## Independent reading

Follow [review-cycle.md](review-cycle.md). Freeze the unprompted reading first. Send only proof/contrast.json to the same reader with the images still available. Withhold the task, plan, references, answer, rubric and previous scores. Ask the reader to ignore names that announce the conclusion, retain necessary technical labels, and locate the evidence that distinguishes A from B. Save proof/contrast-read.json with reviewer, packet_sha256, first_read_sha256, choice (A, B, both, neither or unclear), location, evidence, difference and boolean distinguishable. Choose both if both alternatives fit. No guessing. Freeze that record before revealing any evidence. A choice is a diagnosis, never a substitute for peer review.

After disclosure, verify the match to the actual task, the strength of the alternative and the scientific source. Challenge a correct guess based only on titles. In the figure row include contrast_read_sha256 and gates.contribution. Use the existing per-view checks and content.* rubric items to identify the decisive mark, what the alternative changes, and any stronger omitted object. An ambiguous or incorrect reading, trivial rival, ungrounded relation or unresolved misconception requires revision regardless of points. Preserve the reader's original answer. If the test itself was weak, repair the plan and follow the [review stopping rule](review-cycle.md#stopping-rule). The scripts verify structure, binding and the recorded decision. They cannot certify the truth or quality of a visual argument.

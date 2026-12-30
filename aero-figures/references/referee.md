# Required independent subagent review

This is the scientific and reading review. For explanatory figures also read [visual-review.md](visual-review.md). After the blind stages inspect proof/comparison.pdf and justify each 4/4 separately in the figure row under exemplars. Do not see, write or influence the other reviewer’s visual report. A scientific pass is provisional.

In the structure proof identify a scientific object, the visible handoff and the endpoint. Inspect every row. Reject an all-text explanation or a whole row of repeated empty boxes, allowing concise ports or abstract conditions attached to real evidence. A connector, plain fill or decorative icon does not pass this test.

Check the actual artwork for questions, even without punctuation. A question anywhere requires revision. Keep the study question in the brief. For explanatory panels, read all labels together and reject prose, sentence-like headings, redundant wording and excessive total text. Prefer terse noun phrases. Preserve necessary units, scale labels and evidence status. Never ask for a full question on the page.


Read [subfigures.md](subfigures.md) before planning and reviewing. Inventory real scientific views, including a simple algorithm, a simulation or measurement field, paired results and other relevant objects. Record the decisions in plan.subfigures for all new R2, A2, P2, F1 and mixed diagrams. Select by scientific need. Inspect each evidence crop and require an independent per-view verdict.

Every publication figure, including a small edit, needs a verdict on the exact final artifact from a separate reviewing subagent who did not design or draw it. Use a fresh context where available. A subagent that produced a transfer test is still an author of that test. Never use that agent to approve it. Do not pass previous scores or a desired verdict to the reviewer. A reference library or structural lint tool cannot substitute for review.

For roadmaps first complete the anonymous image reading in [roadmap.md](roadmap.md) with a fresh subagent. Do not send the task, expected family, evidence, captions, author labels outside the figure or prior feedback in that message. For all families with proof/contrast.json, first freeze the unprompted reading. Then send only that file and collect the separate response under [scientific-content.md](scientific-content.md#independent-reading). Share the rest only after both readings are frozen. Add contrast_read_sha256 to the example figure row and contribution to its gates. A weak rival or ambiguity requires revision.

After the required anonymous readings, check each depiction against [engineering fidelity](engineering-fidelity.md), including the weakest inset and actual source state. Verify source and visual claims independently. Reject a stock replacement, false locator or fabricated precision even when the main question is answered. Then apply [composition.md](composition.md). Check the representation independently of technical compliance. Distinguish evidence absent from the project from a missed opportunity to show available physics. Identify one strength a revision should preserve. Report a gap to the reference separately from the five scores.

Give the reviewer the question, evidence boundaries, current user feedback in their own words, target journal or discipline, figure files, input data and script, rebuild evidence, caption and same-task exemplars. Include the following instructions. Allow independent reference selection. Do not ask the reviewer to edit the figure.

> Inspect the actual publication PDFs at intended column width, in grey and at thumbnail size. Check the plotted values, units, axes, claims, arrows, geometry, branch meanings and caption against the inputs. Verify [illustration sources and separate placements](illustration-workflow.md), live vector layout, embedded Times New Roman for every glyph and a runnable source for each figure and its editable PowerPoint. Check the technical and rebuild records. Identify a real same-task published example per figure and inspect its visual composition. Record the journal and figure, a concrete match and a material difference. Indicate evidence limits if only author manuscripts are available.
>
> Specifically test the user's concerns about unmistakably AI-styled figures. Look for arbitrary coloured boxes, left accent strips, repeated slide headings, excessive cards, meaningless silhouettes, vague arrows, or decorative fills. A grouping or a physical region may use a fill if its role and boundary are defensible. Ask whether the graphic itself follows established practice for this question and whether a simpler alternative removes a decoding step. Treat schematics and architectures with the same rigor as data figures. A technical pass alone cannot earn a style pass.
>
> Apply acceptance.md per artifact. Return a Chinese review with concrete issues, any failed hard gate, a same-task reference, remaining limitations, a pass or revise verdict and five scores for a pass. For a rejection use the short form in review-cycle.md. Also write verdict.json yourself using the schema below. Reject the file on a failed hard gate, unsupported comparison, any score below 3 or a total below 17. Include the exact PDF SHA-256. Leave the drawing unchanged.

## Two passes, without priming

1. Use the anonymous files and order in [review-cycle.md](review-cycle.md). Freeze the first reading before access to the job, its name or the author’s planned interpretation. Record what changes, which object can be followed and what is still ambiguous. Check all symbols and formulae in the original. The suppressed version is a diagnostic, not a requirement to identify variables without labels.
2. For explanatory work, apply the [local and language checks](review-cycle.md#check-local-meaning-after-the-blind-readings) alongside the whole-page reading. Read the question, plan.json, actual reference graphics and captions, data, script and technical records. Compare with the unprompted reading. For every relation key identify the precise location and the evidence. For roadmaps, methods, architectures, mechanisms and explanatory mixed panels apply mechanisms.md. Could the named operation be swapped with another while keeping the drawing? A missing operation, an unsupported stage, or a cosmetic match to a paper requires revision even at 20/20. For plots check coordinates, variables, denominators, scales, samples, encodings and error cases.

The independent reviewer writes referee.md in Chinese and verdict.json in the isolated scientific workspace. Start with the unsigned template from `scripts/review_brief.py SCIENCE_DIR science` after frozen readings. It supplies file hashes. Replace the example values with real observations. An audit-only rejection can be logged without a production packet. It cannot authorize publication.

```json
{
  "reviewer": "subagent name",
  "independent": true,
  "packet_sha256": "packet digest",
  "figures": [
    {
      "id": "ID",
      "first_read_sha256": "SHA-256 of the frozen proof/first-read.json",
      "sha256": "PDF digest",
      "scores": [
        0,
        0,
        0,
        0,
        0
      ],
      "verdict": "revise",
      "reference": "paper and figure with precise feature",
      "reason": "reason for the verdict and any necessary revision",
      "structure_reading": "first-pass observations before reading the plan",
      "limitation": "what cannot be concluded",
      "gates": {
        "science": false,
        "representation": false,
        "same_task": false,
        "appearance": false,
        "source": false,
        "lettering": false,
        "subfigures": false
      },
      "observations": {
        "transfer": {
          "location": "panel and position",
          "evidence": "visual evidence or missing operation",
          "shown": false
        }
      },
      "operation_visible": false,
      "substitution_test": "alternative and what distinguishes it",
      "fill_justification": "scientific mapping for any flagged fill",
      "selection_check": "Explain the chosen and omitted views",
      "lettering_check": "Inspect notation, terminology and caption against the audience.",
      "subfigures": {
        "stencil": {
          "source_check": "Trace the source samples and weights",
          "visual_check": "Locate them and check the transfer at print size",
          "faithful": false
        }
      }
    }
  ]
}
```

For each planned style read selection.md. For selected results read results.md after the blind reading. Answer each result.* item independently. For mixed results operation_visible describes the visible comparison. In substitution_test name the actual mistake a swapped case, field, timing or denominator would cause. Do not demand a processing diagram. Compare the actual view against the original source and the user's choice independently of the author’s test. In the figure row add "style":{"code":"F1","location":"specific coordinates or panel","evidence":"what is carried from the exemplar and what differs","matched":true} with the appropriate code. Reject an overall title, including a text box that acts as one. Local variable names, units and subsystem identifiers are valid. For every new PPTX inspect the file, its rendered appearance and editable primitives and include pptx_sha256 in the figure row. A technically valid file can still fail the style gate.

Use pass only after all applicable gates and observations are satisfied. Both operation_visible and substitution_test are required for roadmap, method, architecture, mechanism and mixed jobs. Supply fill_justification for findings in proof/panels.json. Never write a verdict on another reviewer's behalf. Use workflow.py accept as the sole release check. check_review.py alone validates historical scores and PDF identities only. The orchestrator must verify who performed the review and act on new feedback. A script cannot authenticate a reviewer or establish visual quality.

For A2 apply [hierarchy.md](hierarchy.md) from plan through acceptance. Freeze both anonymous readings before disclosing the brief. Missing visual hierarchy overrides all scores.

For every new packet also apply [review-cycle.md](review-cycle.md). For a pass the figure row requires checks for every question in proof/rubric.json and a list named issues. A rejection must include at least one required repair with its location and verification method. Do not use a previous verdict for another packet.


### Correspondence across views

Apply [the cross-project checks](transfer-tests.md). Whenever the rubric includes reading.correspondence, add three nonempty, distinct strings inside that check alongside location, evidence and passed. Use swap for a specific wrong association, cue for the visible distinction and consequence for the inference that changes. Report reading.prominence independently. For reading.landmark cite the source relationship and describe what survived in the actual crop. If a necessary cue is missing, say what is absent and return revise.

# When to replace a picture with words

Judge one claim at a time. Define what a reader must infer and the nearest wrong reading that would change a conclusion. Compare the proposed marks with the source at the intended publication width. Cover explanatory sentences while keeping essential identifiers, directions, units, keys and exact notation. A label can identify an accurate mark. It cannot contradict, correct or excuse a misleading mark.

## Check the intended reading

Before accepting or dropping a view, find the answer to three questions in the existing plan and actual artwork. No extra form is needed.

1. Which visible feature is the evidence? Locate it in the project record, the local crop and the final page. An empty slot or an unfinished rendering calls for an asset, not a text replacement.
2. What do the marks mean? Identify each unfamiliar symbol, arrowhead, line pattern or colour role in its label, key or caption. If naming it settles the reading, retain the drawing. If the geometry contradicts the intended meaning, a key cannot repair it.
3. What would a reader infer incorrectly? Trace the most confusable edge or visual pairing in both the proposed view and its best alternative. Restore the minimum identifiers. If the wrong interpretation disappears, keep the corrected view. Otherwise apply the failure tests.

These checks adapt the questions on evidence, notation and reader risks in the [CVPR-Figure planning guide](https://github.com/ChizkiyahuOhayon/CVPR-Figure/blob/main/static/core/contract.md). The decision thresholds below apply to this workflow.

## Four failure tests

| Code | Decisive failure | What to try before switching |
|---|---|---|
| unsupported_visual | The statement is supported, but a depiction would assert unknown geometry, order, values, proportions or a mechanism. | Remove unverified detail. Try a neutral schematic without invented precision. |
| false_relation | Following the marks gives a materially false relation, such as reversed direction, wrong membership, causation from correlation or a measurement presented as an input. | Change grouping, links or viewpoint. Verify the transfer against the actual source. |
| ambiguous | Two scientifically different readings still fit the same marks, or only a sentence can state the decisive condition, exception, dependency or scope. | Test the rival case with identifiers intact. Try a paired contrast, exact notation or a clearer encoding of the condition. |
| print_loss | At publication size the feature that distinguishes the alternatives merges, vanishes or cannot be traced, even though it is clear when enlarged. | Try a crop, detail view, different projection, aligned comparison or a redistribution of space at the same width. |

One material failure that survives the best credible alternative is enough. If it is unclear, ask an independent reader to report what the marks imply before revealing the intended meaning. Require a specific wrong inference or missing distinction. A preference for a different style, an unfamiliar name, lack of a ready-made asset, a failed tool call, effort or an initial bad rendering does not qualify. No need to generate a knowingly false depiction just to reject it.

- **Keep** an accurate drawing that only needs an identifier or conventional key. A trace that needs a unit is still useful.
- **Redraw or reselect** if the distinction can be shown faithfully. A hidden interface may become clear in section. Another verified result may expose the effect.
- **Replace** if the distinction still fails. Delete that graphic and its obsolete leads, keys and references. Put the shortest accurate phrase at the relevant point in the surviving view. State the condition or direction explicitly. Do not retain a misleading thumbnail beside a corrective sentence. Keep the rest of the figure intact.
- **Omit or qualify** when the underlying claim itself lacks evidence. Words cannot turn an inference into a fact. Omit details whose removal costs no understanding.

For example, a sequence diagram implying a fixed order is wrong if either task may finish first. Draw two independent branches if that expresses the rule. If the decisive exception depends on a contractual condition absent from the paths, replace the speculative ordering inset with the exact condition, such as “Priority applies only during recovery”, when the source supports it. For a material with unknown internal structure, keep its verified exterior and replace an invented cutaway with the documented material class.

## Plan and proof

Only for actual local replacements in architecture, method and mechanism plans, use `content.text_replacements`, a mapping keyed by the retired view ID (assign a temporary ID if it never entered the plan). Give each entry:

- `owner` — surviving view key containing the replacement. Bind `source` to a project input in that view's sources and provide a precise `locator`.
- `failure` — one code above. Record `misreading` (what the rejected marks would imply), `alternative` (the best other visual treatment) and `remaining_error` (why that treatment still fails).
- `text` — the actual short, editable phrase in the owner crop, with wording traceable to the source. Remove the retired view from active artwork. Ordinary identifiers, legends and caption limits need no replacement record.

If the main subject illustration itself fails, use `content.subject_view` with `decision` set to `text`, its `subject` and `question`, and `replacement` set to the corresponding retired ID. Preserve the essential system structure. A text explanation does not count as an illustration. If the entire requested visual would mislead, give the supported statement directly and report that no faithful graphic could be produced. Do not pass a text-only page as a figure.

For each replacement, the scientific reviewer checks the exact claim and alternative against the cited source, and the visual reviewer checks the absence of the retired marks and the legibility and placement of the words. Reject a surviving misleading graphic even if its ID changed. A file check can establish the presence of a phrase, not whether its meaning is accurate.

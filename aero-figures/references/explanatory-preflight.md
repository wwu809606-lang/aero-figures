# Boundaries and lettering at publication size

Draw each principal stage or subsystem with a closed, solid, neutral outline, ideally as one vector rectangle. Keep proper gutters, aligned edges and uncluttered ports. List actual frame headings in frame_titles. Leave ordinary operation labels and symbols inside their parent. Give each frame heading a unique live text anchor entirely inside its own frame. Group individual nodes of the same network, physical vectors on one object and labels of one plot within their parent. Never use page borders to stand in for multiple components.

Add the following keys to the figure plan as appropriate. The anchor may be a unique substring of a long heading. Identify all independent inner components as well as top-level panels. Include frame_titles in mixed figures with explanatory insets. If a standalone diagram only has numbered or parenthesized letter headings, the checker can infer them. Explicitly inventory any additional units.
```json
{"frame_titles":["Input geometry","Standardization","Shared layers","Force prediction","Independent CFD"]}
```
Do not reuse a parent enclosure for one sibling. Enclose body content, not just its heading. The checker tests sibling containment and text that escapes the frames. For each nested unit with a separate text label in its body, map its title anchor to a list of those labels in frame_contents. In mixed art, specify this mapping for all explanatory units so unrelated quantitative text remains unrestricted. For geometry-only content, verify the complete extent by inspection.
```json
{"frame_contents":{"Input geometry":["Upper surface","Lower surface"],"Independent CFD":["Pressure and shear"]}}
```

Use upright black type throughout. A formula is the only exception for italic mathematical symbols. Keep units, acronyms, words and panel identifiers upright even there. Only for actual formulas, add formula_regions, each with expression and crop [left,top,right,bottom] as fractions of the page from the top left tightly covering the exact formula. Verify the glyphs manually. Never declare a whole stage or ordinary label as a formula.

Run workflow.py proof on the figure job. The sibling plan.json must match the PDF stem and id. Inspect proof/audit.json under explanation. Missing or shared title frames and undeclared italic runs fail the preflight. A single open line, an invisible outline, or a background patch does not establish enclosure. A technical pass cannot detect every missing semantic part, faux slant, overpainted edge, unusual contour or oversized formula crop. In the independent review, name each separate component, trace its actual full perimeter on the grey proof and inspect every non-formula label. Reject a missing frame or sloping non-formula type.

## Identifier check

Keep internal codes out of all visible text including keys, screenshots, insets and slides. Rename cases by their meaningful difference. An internal record identifier stays in data provenance. A genuine published designation can identify a test in the caption. For a study overview prefer “Flat-plate transition” and “Fixed-angle drag stability” to opaque model codes. Retain a public designation on a scientific plot only if it is essential to distinguish the actual subjects. Never remove quantitative ticks, dimensions or a necessary control condition.

For every plan, list private labels as exact strings in private_labels, including any case names the user wants outside the artwork. The PDF audit rejects these and the job ID. It also rejects numbered roadmap headings. Review identifier_candidates in the audit for undeclared codes. The heuristic cannot identify all project names or distinguish public scientific names automatically. Read the source labels and the figure itself.

## Short labels

- Test under-explanation as well as crowding. Read marks and [short labels](english-labels.md) together without the caption. Recover the aim, comparison, controls and proposed endpoint. Hide the headings to test the grouping. Hide text only to check physical identity and visual correspondence. Neither isolated layer needs to tell the entire story. A short operation phrase belongs beside the relevant geometry or between its inputs and output. Do not substitute a plot for every step.

- Never print interrogatives in the artwork. Removing the question mark alone does not fix a question. Keep the question in planning notes. Use a compact subject label only if needed.
- Write one short noun phrase per label. Use the shortest natural wording that retains the intended relation. Use technical terms intact. No prose in title bars, panels, keys or arrows. The external caption may use sentences.
- Replace a question about equal-lift drag resolution with “Equal-lift drag resolution”. For a skin-friction comparison use “Skin friction” as the heading and place “Measured” and “Predicted” beside the corresponding marks. Reserve “recovery” for an actual recovery process. Use “Proposed validation” to preserve status.
- Read the whole panel, including wrapped lines. Cut repetition, merge redundant stages when scientifically valid and remove headings that only describe the diagram type. Never divide a sentence into several labels to evade a check. Prefer one meaningful drawing over several text boxes. Keep all distinct components framed.
- Inspect the word count, longer lines and sentence warnings in proof/audit.json. They guide editing. They are not a universal word quota. Even when counts are low, reject dense collections of short labels, questions without punctuation, and labels doing the work of a caption. Review the source, final PDF and any slide. Automated checks cannot recognize all languages or text paths.

## Review the drawing inside each frame

A short label and an occupied rectangle do not guarantee a useful drawing. Examine the figure at final width and again without labels. Record the weakest panel and the exact distinction lost there.

- Identify the main object before laying out frames. Keep a closed boundary around every distinct subsystem. Reduce the prominence of internal rules, nested frames and repeated headings when they compete with the evidence. Budget space from the smallest meaningful difference, not from the number of stages.
- Test adjacent views after hiding the text. If two different operations reduce to the same rows of dots, depict the physical operation that differentiates them. For transition, use an actual plate, recovery trace or marked recovery location when supported. A row of sampling symbols alone only describes acquisition.
- For small changes in geometry, preserve the real angles and add an aligned datum, superposition or enlarged detail. Avoid comparing tiny isolated silhouettes with no reference. Prefer one common reference and a legible difference over two near-identical drawings.
- Attach each line, bracket, band and filled region to the physical quantity and reference it represents. Avoid floating bars or arbitrary marker counts. Retain scales for quantitative evidence. Never invent an outcome or magnify an effect without disclosure.
- The principal comparison should carry more visual weight than a legend, arrow or border. Reserve colour for a real distinction and preserve its meaning across views. If a proposed test has no observations, identify its design and leave the outcome open.

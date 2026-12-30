# Engineering presentation

For explanatory layouts, [group ownership](hierarchy.md#levels-and-colour) takes priority over generic white-ground and dark-ink defaults for background regions. Preserve contrast and calibrated scales.

## Design each view at its final size

Follow [the illustration workflow](illustration-workflow.md) before choosing a template. Compare the visible subject with the frame at intended width. If headings, blank margins or long arrows dominate, enlarge the subject, choose a better viewpoint or reflow the row. Preserve physical aspect, scale, real separation and room for labels. Compare the weakest inset with its source using [engineering fidelity](engineering-fidelity.md). In `proof/panel-proof.pdf` check the [placed colour and unlettered crops](subfigures.md#panel-tests).

Show the operation that distinguishes the study. For a model, check a branch against the actual topology. Use black nodes and links in a dense network. For an optimizer, a verified local update can clarify what changes. A decorative radial swarm can imply a false common destination. Never invent data or hardware to enrich a view.

Plan [local reading order](design.md#local-reading-order) independently of page order. Within a panel prefer left to right or top to bottom. A returning row does not reverse a neural network or test sequence. Preserve physical directions, axes and genuine feedback. Align ports before routing. Prefer straight arrows, retaining bends for real branches, feedback or obstacles. Check each crop alone, then [trace the handoffs](design.md#process-connectors) across frames.

## Required boundaries and type in explanatory drawings

Give each distinct stage, process or subsystem a **thin dark closed frame** and a short black upright title. Include independent nested units. Keep marks of one physical object together. A page border, tint or dotted divider cannot replace a stage frame. Use white interiors by default or a meaningful shared background to make membership clear. List unique single-line anchors under `frame_titles`, including inner units. Inspect the [preflight](explanatory-preflight.md) and the actual page.

Keep technical roadmaps free of results. Show prescribed inputs, operations, alternatives and planned checks. Move measured responses, scores, rankings and pass/fail patterns to results. Apply the [stage and results checks](design.md#stage-frames-and-results).

## On-figure wording

Use short physical noun phrases. Avoid questions, commands, sentences, repeated titles, stage numbers, run values and displayed formulas. Preserve essential identities, signs, units and conditions. Put definitions and calculations in the external caption or methods. Keep job, run, catalogue and revision codes in provenance. List known forbidden labels under `plan.private_labels`. Apply the [label checks](explanatory-preflight.md#short-labels).

Use **baseline** only for an established starting configuration or comparator. A shared test suite may be a **benchmark**. For physical comparators prefer a role such as **Reference airfoil** and keep the designation in the caption where appropriate. Justify **foundation** in context. Check [audience and notation](subfigures.md#audience-and-notation).

Use upright lettering throughout explanatory figures, including isolated variables, headings, captions and keys. Reserve italics for mathematical symbols inside actual formulas. Use conventional notation in quantitative plots. Keep panel identifiers and their parentheses upright and regular in all figures and cross-references.

## Colour and spacing

Use white paper and pure black (#000000) lettering, axes, ticks, leaders, direction arrows and single traces. Use dark saturated colours for distinct identities or calibrated quantities. Carry identities across views with a second cue such as dashing, shape or open versus solid marks. Inspect colour and grey. Avoid decorative washes, arbitrary card colours, accent strips and shadows. Apply [fill rules](fills.md). Preserve cited originals separately.

For quantitative series use the [journal palette](panel-colours.md) and `aero_style.series_colours(n, role)`. Preserve scale, sign, units and uncertainty. Use a dark calibrated scale and explicit isolines for new fields.

Align related content, baselines and column edges. Check [spacing](colour-space.md#whitespace-limits) before review, including local voids split by rules. Reflow unused space. Retain gaps needed for a specific, independently checked comparison or physical constraint.

## Universal requirements

Use a single-page PDF with live embedded Times New Roman including math. Default to 89 or 178 mm width and at least 7 pt even for subscripts. Use at least 10.5 pt for math with one level of scripts. Keep evidence plots and layout vector. Preserve verified journal inserts and approved native images as separate placements. Exclude extracts with incompatible lettering. Never outline type or flatten the page. Report missing inputs or glyphs. Never redistribute licensed fonts.

Supply editable layout and evidence sources plus approved assets. For Matplotlib data or layout use [aero_style.py](../scripts/aero_style.py). Call `setup()` before axes, `canvas(width_mm,height_mm)`, `panel(fig,x,y,w,h)` in millimetres from bottom left and `export(fig,path)`. Dependencies include PyMuPDF, fontTools, NumPy and Matplotlib 3.10+. Verify requested extra formats too. Write English for the paper and Chinese for user reports.

# Colour hierarchy and spacing

For explanatory layouts, [group ownership](hierarchy.md#levels-and-colour) takes priority over generic white-ground and dark-ink defaults for background regions. Preserve contrast and calibrated scales.

Use the current brief and the selected aspects in [selection.md](selection.md).
For a revision, compare to the supplied figure at **equal placed width**. Identify
the first object seen in each, the smallest necessary distinction and the largest
unexplained gap. Solve the source of each problem before changing the palette.

## Panel alignment

Choose shared column edges and row anchors before placing labels. Let the
scientific content determine the column widths. Check each gutter from top
to bottom with the lettering hidden, then compare panel label origins and
baselines on the final PDF. Account for tick labels, keys, leaders, dimensions
and legends. Where views share a physical datum, align it when the projections
permit. Distinct projections may need different scales.

If one view overruns its column, redistribute space by role. Keep auxiliary
views at their smallest clear size. Reposition annotations, keep type at publication size, preserve the
aspect of physical objects and leave matched scales intact. Moving a panel tag
alone cannot fix an overhanging field. Deliberate spans and insets follow their
parent geometry. Avoid forcing them into equal cells.

In layout.json, spacing.panel_grid gives candidate column offsets and row
baseline spreads in mm for regular arrays of parenthesized letters. Treat the
result as a prompt. Verify the actual rows, content edges and clearances even
if all offsets are zero or the heuristic finds no grid. Exclude cross-references
and variables from the comparison.

## Panel lettering

Keep identifiers and locator references upright, regular and pure black. Use plain
text, e.g. `ax.text(x, y, '(a)', fontstyle='normal', fontweight='normal')`. A
physical variable such as chord $c$ keeps its mathematical styling. Inspect the
actual PDF, including insets. In layout.json, type_check.panel_candidates reports
parenthesized letter prefixes and their styles. These are hints. Check unwrapped
letters manually and distinguish parenthesized variables from panel identifiers.

## What deserves colour?

For explanatory work, compare the first place the eye lands in colour, in grey and with the lettering hidden. Check whether it helps locate the decision, physical cause or comparison. A correct mapping can still dominate the wrong object. If a repeated body wins attention over a paired sample, reduce the area carrying that colour while preserving the identity on each necessary mark. If bold headings or enclosing rules dominate in grey, lighten their typographic weight and keep the required frames thin, closed and legible. Check that space protected by the largest gap separates distinct groups or permits an important detail to be read. When it only lengthens a connector, bring its endpoints closer and enlarge the distinguishing feature.

Avoiding pastels does not mean stripping colour from a scientific comparison. Preserve a clear, non-pastel colour for each meaningful identity where helpful. Carry it across geometry, measured points, comparison intervals and downstream labels via coloured swatches or symbols next to black text. Use shape, dashing or open versus solid marks as a second cue. Distinguish a family of cases from different solver settings without assigning every subplot its own hue. Inspect the colour original for missing distinctions as well as the grey proof. Keep black single traces. Never use arbitrary colour to fill a quota.

- Begin with a white ground and black marks in each panel. Remove decorative fills. A lone outline, plate, foil or domain usually needs a contour, section lines or texture only. For an integral or limit try sparse hatching. Avoid low-contrast strokes and decorative stage tints. Reserve light backgrounds for identifiable owners in explanatory work.
- Introduce a restrained dark hue only where it separates identities. Test dashes, open versus filled marks or shapes with the colour removed. For new work use only dark inks. Map actual values over the complete calibrated dark range and give a separate labelled zero or isoline where useful. For uncertainty prefer bounded lines or hatching. Keep quantitative marks legible without low-alpha fills. Preserve original paper examples as published.

- Reserve colour for a measured quantity, a persistent case identity or a feature
  the reader must distinguish from another object across panels. Use pure black (#000000) text, including math, legends, panel letters and direct labels. If text is hard to see, move it outside the dark region and use a black leader or a small white knockout. Use pure black for a lone curve even if another panel contains a field. Do not assign different colours to fragments of the same series. For multiple series encode identity in colour and line or marker shape, with black legend text. Preserve consistent identities in linked panels. Check the PDF text samples in layout.json, including grey overrides.
  Describe form with a black outline and distinct dark faces. Avoid gradients that
  resemble surface data without a variable. Keep data keys visually distinct.
- Compare genuinely different treatments on identical geometry when colour is open
  or disputed. Try neutral geometry with only the data in colour, then a selective
  accent on marks only when it disambiguates two or more cases. Check which reading survives a brief
  look and a grey proof. A draft palette is local until the user selects its scope.
- Preserve selected palettes, especially the meaning of signed scales and case
  identities. Keep colours, limits, zero and normalization fixed across equivalent
  measurements. If a signed palette already uses blue and red, check whether an
  adjacent decorative use could imply a sign. Avoid making every label an accent.
  Use [contrast_check.py](../scripts/contrast_check.py) on the actual mapped samples.
  Check small marks against their local backgrounds, including in greyscale.

## Distinguish shape from a field

For a vortex, ask if the radius denotes speed maximum, core convention, contour or
physical boundary. Look at the same phenomenon in the cited figures. A thick rim,
flat cap or saturated tube can read as solid material. Try a fine black locus
with a black direction cue. When available, register a sourced planar field to the
same axis and reserve the colour key for it. Verify the section independently.
Shading may describe depth. Do not use grey shading as a substitute for black type.

## Whitespace limits

These are working defaults for this user's paper figures, not journal rules.
At final size keep each outside margin at most 3.5 mm, each uninterrupted
internal horizontal or vertical gap at most 5 mm. Use the inspection already included in proof.
Check spacing.limits in layout.json. Crop unneeded margins at source, reflow
rows, adjust column widths together and enlarge the decisive content. Check
that the nearest ink stays visible. Never pad with a border, grid, rule,
unneeded text or symbols. Preserve equal metric scales and real distances.

An overrun blocks proof unless plan.space_exceptions maps its exact ID
(e.g. "margin_left" or "vertical_1") to a concrete reason for that location.
Specify the protected quantity or placement constraint and the harm of closing
the gap. Re-run plan and proof. Each exception requires independent confirmation
on the final PDF and a fresh check if its location changes. Never approve
decoration, unused canvas or convenience. Empty or stale exceptions fail.

When at least 30% of sliding 6 mm windows are blank, inspect local regions
explicitly in review. Identify the largest blank area and the primary object or relation
that would benefit from reclaiming it. Require revision for avoidable slack. A sparse data range,
a shared comparison axis or separation to scale can be necessary. Test the
same content at the same scale. Even below the trigger inspect local gaps
inside the page and prevent oversized plotting ranges. Thin marks may interrupt
an otherwise empty band.

## Inspect frame interiors

On an explanatory page read `proof/layout.json → spacing.views`. The per-view estimate removes live text boxes and likely frame lines. Check the two occupied spans, gaps left/top/right/bottom, any interior hole and each placed subject in `art`. A narrow wing may need one long dimension. A frame, long arrow or offset label must not hide an undersized subject. A generated asset can have empty internal borders even when its file fills the slot. Use a better crop at the permitted source or choose a different asset or slot. Never distort proportions.

Classify the item before resizing. For secondary views first tighten the enclosing frame while retaining internal boundaries and legible calibration. Reclaim space for the primary action. Enlarge only when an essential feature cannot be read at the intended size and the change preserves the overall reading order. Keep aspect ratios and matched scales. Inspect the resulting reading at the paper's placed width. A flag locates a possible defect. The visual reader must give a specific loss from tightening or require repair. Check the worst view even with no flags.

## Find the source of the gap

The inspect and proof steps include `spacing` in layout.json. When explicitly comparing two available versions
run `python3 scripts/space_check.py previous.pdf candidate.pdf` from the skill.
The report estimates margins, uninterrupted bands and the percentage of all possible
6 mm square windows wholly blank on white paper. A blank window is a pointer to
possible slack. It is **not** a target for ink coverage. Compare like content and
scale. The measure misses gaps split by rules and may ignore very pale marks.

| Observation at placement size | First edit to try | Protect |
|---|---|---|
| Wide outer margin | Refit the canvas at the agreed width | Bleed, strokes, outer tick labels and panel letters |
| Long gap across a row | Move the row as a unit or remove redundant headings and reclaim height | Room for units, negative ticks and panel grouping |
| Small body in a large domain | Use a locator and a larger section, or pair an overview with a shorter view | Camera, aspect, origin, and the meaning of distances |
| Unused plotting area | Compare a different panel aspect or place a linked detail where no observations are hidden | Data limits, tails, errors and common scales |
| Large open area conveys motion, support or true separation | Retain the space and explain its role if unclear | Physical extent, cases with missing data and causal direction |

Reserve gutters according to grouping. A gap separating unrelated views should remain
distinct from the distance between a label and its object. Do not fill a gap with
new cards, data-free picture elements, duplicated legends or extra annotations.
After reflow, compare the real PDF, label-free view and grey proof. Check whether
a connector or leader now points into the next panel. Verify critical dimensions
again and keep live type readable. A tighter canvas alone does not prove improvement.

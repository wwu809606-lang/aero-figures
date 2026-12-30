# Choose what the reader must see

Use this decision during planning or revision, before applying [selected styles](selection.md).
Use the existing plan and review fields, including [content](scientific-content.md) for explanatory plans. No extra drawings are needed. For a framework apply [layout tests](framework-design.md#framework-layout-tests) to the primary path, wording and competing examples.

## Find the observation that decides the question

Start with the paper's claim or the comparison the user asks the reader to make.
What could change while almost everything else in the picture stayed the same?
Name the observable that would reveal that change, its reference and the relevant cases.
For example, two predictions can have the same peak lift and different times to peak.
A parity plot of maxima answers the amplitude question. A trigger-aligned history reveals the delay.
If the trigger is missing, limit the claim to what the records support.

Compare plausible views of the **same evidence**. Change the projection, independent
variable, grouping or link between observations. Palette changes do not test the choice.
Prefer the simplest view in which the reader can distinguish the competing interpretations
at publication width. Give that comparison most of the space. Add a second view only
when it resolves a specific ambiguity or supplies required context.

## Choose the main comparison

Keep the original request or study objective in the brief. In a blind trial derive
it from permitted text before inspecting data subsets. Ask which comparison would
change the answer, what stays fixed and what must be read together. Separate the
minimum evidence for that claim from interesting secondary questions. For example,
identifying the better rotor model under yaw requires the other models. Finding the
best sampled setting of one rotor model requires its feasible range and a readable
operating point. The same data can support either figure.

Use the existing plan fields. In **question** retain the intended comparison. In
**risk** name the tempting wrong answer. In **layout** lead with the decisive
objects and their common reference. In **alternative** test a simpler view by
removing an inset, calculation or grouping. In a relation **test** state the source
check and what a reader should be able to point to, read or distinguish. If a
required case is missing, seek it in the authorized source before narrowing the
claim. Report partial coverage explicitly. Do not promote a convenient secondary
calculation to the study's main result.

First read the proposed figure at placement size with its caption covered. Can the
reader locate the answer, its condition and a plausible exception? Use a short
black label at a decisive operating point if extracting its coordinates would
otherwise require estimating between ticks. A question about shape alone seldom
needs such numbers. Retain uncertainty and indispensable keys. Leave qualifications
and derivations to the caption. A panel earns space when removing it loses evidence
or makes an important distinction unreadable. Reallocate remaining space to the
primary comparison while preserving scales and physical separation.

## When a projection loses the physics

For an incident vortex and a finite wing, ask which relation matters.

- A plan view shows the tip, symmetry plane and spanwise alignment. Vertical offsets
  collapse onto one line. A root section shows signed offsets, radius and incidence
  relative to the leading edge, but hides the spanwise extent.
- If both matter, register the views with the same leading edge, streamwise direction
  and vortex axis. Distinguish alternative initial positions from simultaneous vortices.
  Keep the section to scale when the dimensions are known. Mark an unscaled domain separately.
- If the question is how a tilted core meets a finite tip, test whether different
  alignments still look identical. A documented oblique view or coordinated cuts can
  reveal the encounter. Retain a true section for distances distorted by projection.
  A perspective box alone cannot establish the encounter.
- An initial axis and radius support a placement sketch. A circulation direction needs
  a sign convention. A velocity profile needs its defining law or samples. Actual grid
  lines and evolved vortex surfaces require their own evidence. Borrow no missing
  geometry, boundary distances or solution features from a reference paper.

## Counterexamples across result families

| Family | What can look the same? | View that exposes the difference |
|---|---|---|
| Experiment | Equal mean error despite opposite biases on the upstroke and downstroke | Separate the measured branches and compare signed residuals at matched incidence. |
| Field | Equal integrated load despite a displaced suction peak | Register surface pressure on the same geometry and scale. Use a matched chordwise cut if peak position is decisive. |
| Mesh | Equal cell count despite different first-layer thickness | Locate the wall station in the domain and show the actual local normal spacing there. |
| Statistics | Identical marginal distributions despite different numbers of paired improvements | Join by unit ID and show signed differences against zero. Without IDs restrict the comparison to the marginals. |
| Combined | The same load trace and snapshots arranged with a different time offset | Key frames to their measured times on the trace. Without synchronization keep the observations separate. |

Use the corresponding [family guide](results.md#choose-the-evidence-before-the-style) for implementation.

## Spend space on evidence

Cover headings, parameters and legends briefly. If a dominant panel becomes an anonymous
rectangle or an interchangeable curve, restore the defining geometry or the discriminating
comparison before refining type or colour. Give a detailed view room to show the smallest
decisive feature. Move repeated settings and conditions to the caption. Keep direct labels
attached to objects, and preserve scale, units, sign, uncertainty and case keys needed to read them.

In the final rendering independently recover a relationship crossing objects or encodings.
For example, two distances between vortex centres can be correct while the drawn chord is
too short. Compare chord to radius in a true section, or event time to the actual snapshot.
For qualitative work, trace what changes when one component is removed. Record the expected
and visible relationship and distinguish a missing source from a poor view of available evidence.

## Preserve what already works

Try the decisive reading on the current draft first. Keep successful scales, registration,
case identities and reading order. If one relation is missing, repair that view locally.
For example, keep a legible scaled section when adding a spanwise locator. If two
possible physical states still produce the same reading, change the representation.
After revision, check both the newly visible distinction and the strongest original comparison.

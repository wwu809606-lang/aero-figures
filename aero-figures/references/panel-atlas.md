# What belongs in a panel

Use a paper to identify a relationship that the new figure can support. Identify the disputed inference, the scientific object required to resolve it and the evidence available. Then choose the minimum combination. A panel can be a local region within a frame, a set of registered observations or a whole view. The presence of letters does not determine its role.

## Retrieval

Use `python3 scripts/panel_content.py FAMILY --options` for the family menu. Search `python3 scripts/panel_content.py FAMILY --task "subject relation"`. Use a specific role if the task is already clear. English and Chinese task cues are indexed. Most paper titles are English. Use a separate query for each independent operation. When the role is set, unmatched alternatives can appear. Read the matches. The available counts describe this sample only. Never select by frequency. For a blind trial first apply blind-drawing.md, use --blind with --exclude for the DOI, full title and all known aliases, and screen returned metadata before opening any examples. Do not browse unfiltered sources, summaries of the target, or the local web index during blind work.

The index stores 500 entries per family, each classified once at thumbnail scale by its main visible relationship, including unlettered regions. This is a screening judgment. Letter or position cues and topic hints come from automatic searches of source captions. They do not establish the number of panels or prove that every depicted quantity agrees. Inspect the chosen figure at full size together with the caption. Verify the original version, variable names, axes and case identity. There are 2,772 distinct DOI strings, some manuscripts may share artwork. The library spans disciplines and manuscript versions. It does not represent journal frequencies. Unresolved or off-task X entries stay in the audit table and are excluded from suggestions. Pure result or outcome-heavy examples are withheld by default in explanatory searches. If explicitly inspecting a hybrid for its setup, discard its outcomes in a study design. Use scientific terms for identities and preserve tracking IDs only in the plan.

## Comparing plausible choices

For each important branch write one concrete rival in the existing plan alternative or omissions and identify what the reader would lose. Record the surviving object, contrast, mark and join in panel_choices. Use these tests even for an unlettered region. Do not infer that a reference figure supplies evidence about the new project.

| Reading problem | First view | Add a view only to recover | Hold fixed or verify |
|---|---|---|---|
| Study design | specimen or common test material | a different intervention, a trial window, a dependency or decision point | assignment and handoff. No outcomes |
| Architecture | parent boundary and actual interfaces | an internal unit, physical port or feedback path invisible at system scale | signal identity, direction and ownership |
| Mechanism | body, reference state and interaction site | a new motion, applied force, perturbed condition or local section | geometry, axes and sign. No inferred force from motion |
| Method | one input at the decisive transformation | failure and repair, memory read/write or one feedback update | same case and invariant. Avoid an invented iteration |
| Experimental plot | directly comparable measurements | another response, phase, spatial profile or residual that resolves an ambiguity | protocol, acquisition order, specimen and uncertainty |
| Field | one calibrated slice or surface | time, condition, variable, reference, mode or linked trace | orientation, phase, mask and units. Compare like quantities on like scales |
| Grid or domain | body and domain with boundaries | actual cell edges, interior stencil or a second mesh level | position, topology, cut and display stride. Shape dimensions alone do not establish resolution |
| Statistics | independent units under one grouping rule | tails, conditioning, paired changes or joint dependence hidden by the summary | denominator, pairing, binning and missingness |
| Composite | the view carrying the claim | localization, attribution or a check against a reference | same case, phase, station or trial. Split unrelated evidence |

## Example of a decision, not a template

For an audit of airfoil design software, a mesh close-up shows discretization. It cannot show a failed check being bypassed. Trace the solver entry, stop and bypass instead, if supported by the implementation. In a different branch, comparing reviewers requires a common corrupted record. Use aligned full and shortened sample windows and trace that same input to each reviewer. Keep a single short criterion at the endpoint. Without the code path or specified window, restrict the claim and say what is missing outside the artwork.

In a grid paper, the same mesh close-up may be the primary evidence. A cut shows actual near-wall spacing. A dimensioned contour answers a geometry question. A refinement series needs distinct meshes in the same physical window. A load convergence plot needs a measured or computed quantity on each mesh. Never substitute one of these for the others.

## Files

The bundled panel-relations.json supplies per-family roles, conditional use, counts and example references. panel-index.json contains compact rows in this order: family, local number, relationship, DOI, figure, title, journal, year, version, source, relative original, caption topics, example flag caption locator type and per-letter topic hints. Hints are automatically derived from possible consecutive caption clauses for 1,563 entries. Confirm the assignment using the original. Empty hints are not a claim of a single panel. Read via the script. The original graphics stay in the optional local atlas. The 27 extended case notes in panel-content.json supplement retrieval. If absent locally, use the listed paper or another verifiable source. The reviewer checks scientific meaning on the actual rendered views after independent first reading.

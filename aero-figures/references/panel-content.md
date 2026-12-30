# Decide what belongs inside each view

For new explanatory designs [invent and compare views](view-options.md) before committing to the layout. Test the strongest missing detail even when using exact notation or an existing subject.

Choose [the medium](illustration-workflow.md) before layout. A scientific view can occupy part of a shared frame. Group repeated multiples only if the protocol, marks and comparison truly repeat. Keep different operations distinct in the crop checks.

Choose [the decisive view](scientific-content.md) before any supporting views. Compare the contribution with the closest plausible alternative, then inspect the corresponding [paper example](panel-lessons.md). A small informative signal can displace a large generic network. Do not promote every tool or file to a panel.

## Supporting views

First read the project, including the small objects that would never appear in a list of headline results. For each branch ask what a technically literate reader could get wrong from its title and main marks alone. Look at input geometry, setup photos if allowed, station tables, local grids, feature order, transformation code, paired records, raw data and diagnostics. Trace the decisive object through its parent. Decide before assigning area.

- A task with a separate claim, scale or long explanation can justify a standalone figure. A detail that only clarifies a parent belongs beside its object, even when it never merits a standalone figure. Integrate a local crop, aligned strip or construction at the point of need. Include it when removal would leave a specific false inference. A single tick, subscript or leader can be sufficient for a minor distinction. Reject repetition and decoration. Leave details out if existing marks already settle the issue.
- For a roadmap show apparatus, controlled inputs and the unpopulated rule only. A trailing-edge locator can identify the wall treatment, CST inputs can explain section variability, and a proposal-to-neighbour segment can explain eligibility. Do not import a realized optimum, error bar, score or simulated flow result into a roadmap. For a mechanism or architecture expose the local geometry, intervention or interface. For a method show the transformation on one object. For a field or mesh localize the plane, refinement or sampled region. For experiment or statistics keep the paired unit, selection or uncertainty visible if material. A zoom of quantitative evidence preserves its scale, units, calibration and source. For a mixed figure apply the restrictions at the relevant level. Never fabricate missing data.
- Anchor the local view by repeated identity, a locator, matched coordinates or a documented transformation. Reserve space before rendering. Preserve the object aspect, black upright labels and readability. No separate frame for a mere mark in a continuous object. Enclose genuinely separate subsystems. Prefer an adjacent detail over covering a scientific feature. If crowded, simplify the competing content or reflow the parent. Respect a request for one simple view.
- For new plans, identify each substantial addition with its own enabled subfigures entry (role "support"), crop, source and panel_choices entry. Put the parent view key and a visible correspondence in figure_form.supporting_views, for example `{"edge":{"parent":"section","link":"The same two leaders meet the marked trailing edge and its grid crop"}}`. Use the immediate parent, including another support if the reader must open a deeper level. Every chain must terminate in an enabled main view. Keep each crop distinct along the chain. The child crop can be inside or beside its parent. Keep the child's own scientific kind and record its deletion test in panel_choices.edge.loss. The regular proof creates a colour and unlettered crop. A simple single view or a plan with no useful extra view uses figure_form.supporting_reason instead, explaining why the strongest plausible addition has no marginal value. This note lives only in the plan.
- After blind reading, the independent reviewer checks the strongest omission, verifies each link in the artwork and tests the parent with its detail covered. Record this in selection_check and the per-view visual_check. If the reader cannot identify the relevant operation or pairing, revise the drawing using the evidence. A caption cannot rescue a missing visual operation.

## Find evidence for the reading task

For a disputed or missing match, use [the index](panel-atlas.md) selectively. Apply [blind exclusions](blind-drawing.md) first where required. Use `python3 scripts/panel_content.py FAMILY --task "phase hysteresis"` with the actual task. Narrow with `--role KEY` from `--options`. A role filter can return alternatives with no term hits. Verify the original, caption and local argument. For an inner operation search its own family while retaining the enclosing figure's restrictions.

Compare the nearest alternative by which inference a reader would lose. Record that once in the existing choice, loss or omissions fields. Keep codes off the artwork and precedents separate from project evidence.

For an embedded sequence, apply [local reading order](design.md#local-reading-order) with the surrounding layout concealed. Keep the operation readable in its own crop, including when adjacent frames are visited in reverse page order.

## Decide before drawing

1. Start with one supported object. State two plausible readings the reader must distinguish. Identify the input that separates them. Pick a mark that changes between those readings. E.g. for a failed mesh check it is the route around the stop, not an image of any mesh.
2. Hold a specific key fixed and vary one thing. Use an overlay if loci remain distinguishable. Use matched panels when occlusion, a change of coordinate or a different operation would obscure that difference. Use a locator and inset for a scale change. For linked views mark the same phase, endpoint, specimen, cut or port. Independent questions can share a page with a stated reason and no invented causal arrow.
3. Compare against the smallest viable alternative. Cover one view. If no scientific inference disappears, merge or remove it. If a mark could move unchanged to a different study, find the real case, constraint or transformation. When evidence is absent, narrow the view and state the missing inference in omissions. Never invent a result, component, mesh or photo.
4. Run the test inside **each** branch. A generic arrow, nested frame, bullet list, decorative airfoil or a diagram in the neighbouring column cannot explain this branch. For a process trace one item through a visible operation. Where labels are essential, blank only explanatory prose and retain axes, keys and concise object names. A short criterion, legend or shared key belongs beside its evidence. It needs no decorative miniature.

## Family decisions

**roadmap**  Reconstruct the study from [project evidence](project-first.md). Tie each terminal criterion to its evidence. Add a detail only if it resolves an ambiguity. Separate shared provenance, parallel comparisons and actual transfers. Choose by what the study manipulates. Trace one specimen across stages, align parallel protocols when only one interface changes, or pair a task with its decision procedure. For an audit show the actual defect and what is held equal. Omit realized outcomes.

**architecture**  Choose by ownership. Locate a signal in hardware and at its port, contrast changed boundaries at fixed endpoints, or separate local state from exchanged messages. Skip hardware without a relevant physical constraint.

**mechanism**  Choose by the disputed physical link. Pair fixed and perturbed states, align desired and applied forcing, or map a measured location to a model variable. A single annotated configuration suffices if no relation changes.

**method**  Choose the smallest executable example. A violated invariant calls for a counterexample and repair, a policy for one update with feedback, a learned representation for a write/read pair. Skip generic pipeline boxes that cannot distinguish methods.

**plot**  Choose the varying dimension. Reparameterize one cycle to separate timing from hysteresis, facet by specimen for coverage, or align a driver strip to the response. For a single contrast prefer one legible overlay. Add a residual only if matched uncertainty or tolerance makes it informative.

**field**  Choose what stays registered. Compare sources on one plane, relate variables in one frame with their own units, or index selected snapshots by parameters. A single calibrated field needs no filler companion.

**mesh**  Choose what must be reproducible. Combine domain and cut for resolution, domain and dimensioned feature for geometry, or input generation and boundary application for inflow. Show a local view only when it resolves something lost at full extent.

**statistics**  Choose the sampling unit first. Split components for anisotropy, joint and marginal views for dependence, or strata for conditional calibration. For paired interventions preserve IDs and show within-pair differences instead of inferring them from unpaired summaries.

**mixed**  Choose a join key before mixing objects. Link path to time and distribution, terms to phase and local sources, or an error curve to selected reference and reconstruction pairs. Without correspondence split the claims or show a single supported view.

## Record and verify

If a template is needed after listing views in plan.json, use `python3 scripts/panel_content.py FAMILY --template JOB`. Merge the printed panel_choices inside figure_form. Use all included subfigure keys, or name real views yourself where there is no inventory. Reuse the inventory's source and encoding. The agent fills the form. Store a source path from that view's staged inputs. Choose kind from geometry, mapping, operation, configuration, sampling, measurement, distribution, field, mesh, comparison, criterion, data or other. This is a role, separate from the inventory's kind. In roadmaps use setup geometry, sampling design, mappings and operations, never measured or solved outcomes. Describe all dependent comparisons even when they share a crop.

For explanatory views include [depiction](engineering-fidelity.md#what-to-record) in the same entry. Declare the rendering basis, version locator, construction and limit. Give supporting details a link type. A registered detail requires evidence of correspondence.

This example shows a handoff in an audit protocol that documents a solver bypass.

```json
{
  "audit": {
    "kind": "operation",
    "source": "inputs/study.txt",
    "depiction": {
      "basis": "relation",
      "locator": "Study protocol, solver gate and dispatch paths",
      "construction": "Route the bypass connector directly from mesh review to solver input.",
      "limit": "Decision paths only. No executed run or observed outcome."
    },
    "object": "Solver dispatch after mesh review",
    "difference": "Normal entry through the gate and alternate entry bypassing it.",
    "mark": "Solid handoff through the gate and dashed connector around it.",
    "anchor": "Both paths end at the same solver input.",
    "loss": "Without the detour the gate appears mandatory for every dispatch."
  }
}
```

For a criterion alone add supported_by with the relevant non-criterion view key. If a shared row contains several criteria, specify the primary key and list every correspondence in anchor. Use `python3 scripts/panel_content.py FAMILY --plan JOB` once to check and lock the plan. Validation checks coverage and input bindings. It cannot judge scientific meaning from prose.

After the required blind readings, have the reviewer check every used crop against object, difference, mark, anchor and loss in the normal visual checks. For an unlettered branch identify the surviving mark and where it is. If the wrong item is held fixed, or obscuring a heading erases the entire operation, return the specific branch for redesign. If a criterion stands alone verify the item it evaluates. For a local edit preserve unrelated approved views and report any out-of-scope issue separately.

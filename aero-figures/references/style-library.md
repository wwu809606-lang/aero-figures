# Choose a source and medium for each view

Read the project evidence and any [blind exclusions](blind-drawing.md) first. For held-out work pass `--blind --exclude-doi DOI` for every known edition before any lookup. Keep `blind: true` and the `exclude_doi` list under `style_library` in the plan. Check aliases and unrelated duplicates independently. Skip unfiltered indexes and examples in blind work.

## Read the initial lookup once

Reuse the initial `python3 -B scripts/select_style.py --start --task "scientific question, evidence and constraints"` result. Each `media` entry corresponds to the same row in `roles` (view, role, original ID, status). Inspect the original at `assets/styles/ID.png`. A selected match proposes a comparison. Check the paper, version, caption, permissions and actual crop before choosing. The preview stays in review materials.

| Medium | Action |
|---|---|
| `journal? KEY` | Check this [credited extract](components.md) first. Confirm object, viewpoint, topology, text, colour, size, permitted use and credit. If compatible, stage the unchanged original with `python3 -B scripts/components.py stage JOB KEY --format auto` for legacy PDF inspection. Use a registered PNG for all new deliveries. |
| `ImageGen` | Inspect suitable journal precedents first. For original work use project facts directly. For visual adaptation pass the permitted image. Follow [asset verification](illustration-workflow.md). |
| `layout` | Use live labels, thin closed frames, alignment and connectors. Any depicted subject needs its own view. A roadmap may borrow reading order and stage boundaries. Exclude outcomes, rankings, result thumbnails and invented examples. |
| `data` | Plot actual measurements, computed quantities, grid connectivity or calibrated spatial records. Preserve units, registration, independent evidence and uncertainty. A role match cannot establish that the records exist. |
| `needs-evidence` | Locate the quantity in a project input and check the calibration. For a purely illustrative subject choose the schematic route. |

For a gap or exclusion, find a suitable independent paper before using it as an art reference. Treat `related_only` as insufficient. An urban scene needs its own source even when the aircraft is already matched. Never use Python or procedural paths to draw illustrative wings, buildings, airfoils, networks, agents or other subjects. A model diagram must preserve the real interfaces. A generated image cannot establish node counts, solver outputs or observations.

## Refine only disputed matches

Use `--search TEXT` for a source or `--style network.mlp@R-D2` for a specific role and original. Omit `--start` for the citation, restrictions, candidate details and checks. Inspect a second original where viewpoint or operation differs. Page composition and individual subjects may use different papers. Pin only justified choices in `plan.json` and leave other enabled views automatic.

```json
{
  "style_library": {
    "brief": "A four-stage design with an illustrative oblique half-wing and a dense network",
    "views": {
      "page": ["layout.research_route"],
      "wing": ["wing.oblique"],
      "network": [{"id": "network.mlp", "original": "N-dense-chem"}],
      "decision": {"outside_library": "A Boolean decision defined by protocol section 3"}
    }
  }
}
```

Use the full brief including exclusions. Keep the supporting input in the view's sources. For roadmap, method, architecture, mechanism and mixed figures with one of these primary tasks, use `figure_form.panel_choices[KEY].depiction.basis` to separate layers.

- `schematic` requires a journal or ImageGen placement. Keep its files, credit or prompt separate from project evidence. Use a project source for original ImageGen art or a reference file for visual adaptation.
- `relation` is for a bare handoff or decision. Type and connect it without drawing a subject.
- `direct` and `derived` require a quantitative view, a named quantity in the view or depiction, a bound project source and a locator. For measured geometry supply the calibration in `depiction.scale`. A familiar section name, CAD file or exact model description alone cannot qualify an illustration for a drawing template.

## Stage once and compare

- `python3 -B scripts/select_style.py --plan JOB --stage-template JOB` copies only eligible quantitative helpers. Standalone data roles also work with `--style plot.lines --stage-template JOB`. Declare returned files and real inputs in `plan.inputs`. Follow [plots](plot-templates.md), [fields](field-templates.md) or [measured geometry](geometry-templates.md) for the chosen layer.
- `python3 -B scripts/select_style.py --style layout.research_route --stage-reference JOB` verifies and copies a local paper PDF for comparison. Use `--library PATH` or `AERO_FIGURE_LIBRARY` when needed. Otherwise obtain the cited edition and check the page. Record the actual match and project-specific difference.
- Plan lock resolves choices into `proof/styles.json` and stages filtered previews automatically. Use `--start --plan JOB` only for diagnosis. Check gaps and placement before drawing. After blind responses are frozen, inspect `proof/style-comparison.pdf` at equal width and the actual output at print size. Address each `style.` and `style_gap.` check and the applicable [visual review](visual-review.md). Cite a file from `evidence_files` for each exception. Report the largest remaining difference and its consequence. Changed art or selections need fresh proof.

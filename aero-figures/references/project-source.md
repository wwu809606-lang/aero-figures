# Understand the project before drawing

For repository-based drawing, use one dedicated .aero-figures/PROJECT.md for all figures of this project. General project documents including root PROJECT.md, README and wiki pages are optional background only where permitted. Never adopt them as the drawing note, copy them into it or edit them. Follow evidence in the actual code and results even when it contradicts the documentation. A blind code-and-results test excludes these documents entirely. First resolve the project location below. Write an independent drawing note before composing the first figure. For later figures refresh changed evidence in that same note. Use the user's language for a user-facing note. For understanding or discussion alone, stop after the explanation. With no manuscript, read the project implementation first. With a manuscript, check claims against code and recorded runs. Never use the paper as a list of labels.

First explain in ordinary language what problem the project solves, what changes for one concrete object, and what would be different without the proposed mechanism. Mark any inferred purpose. Make the following evidence easy to find.
- The actual entry, selected configuration and competing paths. Resolve launcher arguments, config files, defaults, overrides and factory dispatch. State what was executed only if evidenced. A default, option or class name does not prove a run.
- One trace through the system. Start at a named input with units where known. Identify the decisive transformation, what it adds or replaces, the carried state, the real return and where it goes next. Distinguish learned and fixed work, training and use, internal updates and outer steps, observation, prediction and validation.
- Reverse trace. From a result image or plotting function, trace the variable, conversion, axes, time or condition, artifact and producer. Connect it to a run only when identity is supported. Note what cannot be matched. A public repository may not include the run that generated an image.
- Which outcomes are supported, which assumptions are unresolved and what the strongest alternative explanation would be. Keep source locators directly beside claims. Preserve concrete names and file or record IDs for verification, off the artwork.

Derive a figure-specific question from this note. Let the reader see one dominant action and its immediate consequence. Hide everything that merely documents the implementation in speaker notes. Do not draw the headings, table of contents, repository tree or a block per function. Show just the distinctions needed for a faithful account. Make the drawing itself tell the reader what changed.

## Make one note reusable

Use a short opening anyone can correct. State what is observed, what you infer about intent and what a fair test would compare. Give one actual sample, step or decision with file evidence below it. For a proposed experiment distinguish the planned comparison from a recorded outcome. If code only establishes one candidate path, limit the account to that path. Avoid claims about novelty or quality based on code. Make the drawing note self-contained. Record candidate objects with their evidence and the exact step that consumes or produces them. State what the evidence actually shows, what a new schematic would explain and what must remain unknown. Retain the distinctions between a direct input or output, a derived view and a separate evaluation. Resolve material conflicts with a narrow user question only if evidence cannot resolve them.

### Start at a real entry

When given a run, begin with its invocation, scheduler, effective config and recorded revision. Pin overrides and data split. Without a run, identify plausible launchers using the local tool and inspect just the relevant spans. Choose the branch that explains the scientific question. Check what would change under the strongest competing configuration. Inspect inherited methods, registries, overrides and output adapters where necessary. Check shapes, transformations, rescaling and units at the boundaries. If a variable is passed through, say so. Follow actual computations even where variable or log names suggest a different meaning. Where the source is a restricted blind package, use only its supplied file identifiers and locators. Never scan beyond that package or fetch a missing file.

From the skill directory, optional read-only discovery can identify likely entry points. If the launcher is known, use just the second command. It indexes filenames but parses only files reached from the selected entries.

```sh
python3 -B scripts/project_sources.py scan "$ROOT" --limit 24
python3 -B scripts/project_sources.py scan "$ROOT" --entry "$LAUNCHER" --find "$TERM"
```

Use a path relative to ROOT for LAUNCHER. The output is a list of leads. Python and simple launch or configuration paths have deeper support than other languages. A path or import can be ambiguous, absent, dynamically built, unused or outside the search scope. Inspect the referenced code. Read other languages directly. Never run an unknown repository to obtain a summary. Do not copy secrets, datasets, full logs or entire modules into the note.

### Reconcile the two directions

Walk back from a representative result through the variable plotted, selection, preprocessing, file identifier and producer. Match it against the forward trace on run, sample, condition and quantity. Keep a partially matched result as explicitly attributed context only where scientifically justified. Unrelated results stay out. Include critical evidence locally in the note, e.g. `[src/step.py:L18-L32]` for text or an asset ID and crop for a result. Keep unknowns close to the claim they affect. Use [project-first](project-first.md) for a whole research program, handoffs or multiple independent comparisons. Its project map checker operates on authored relations.

For a reusable local note, pin the files cited in brackets and any material assets inside ROOT. Use a fresh record path after substantive changes. Use the existing evidence manifest for external assets.

```sh
python3 -B scripts/project_sources.py pin "$ROOT" "$NOTE" "$JOB/sources.json"
python3 -B scripts/project_sources.py check "$ROOT" "$NOTE" "$JOB/sources.json"
```

Append `--asset relative/path` to pin for each additional file. On reuse, check the selected revision, entry and runtime arguments again. Check returns nonzero on changed or missing tracked evidence. Revisit dependent claims and drawings, then issue a new record. An unchanged digest only establishes byte identity. It cannot detect new untracked files, environment changes or establish that a conclusion follows. Use ordinary evidence locators when byte pinning is unavailable.

## Keep the project account current

Use one dedicated drawing note per research project. Only a verified drawing note may be updated. Keep project code, assets and history untouched. Never auto-commit, push or create a pull request. A blind trial gets an empty, isolated store. Never retrieve another trial's notes.

Choose the location before writing anything.

1. Use the established dedicated location where available. Preserve human corrections to the drawing note. Keep an unrelated document at any path intact. A monorepo can contain multiple independently identified research projects. Use the selected project root. Different figures, runs, worktrees and branches alone do not create new projects.
2. On a working server use .aero-figures/PROJECT.md under the actual project root. Never use ROOT/PROJECT.md as the storage target. Run discovery, status and updates there. Do not silently move work to the client. For an authorized writable local project use the same convention. Leave machine state and backups outside source control. Use an external evidence store for inspection-only tasks, read-only roots or when repo edits are excluded.
3. For a GitHub link, resolve owner/repository and look for an established project account and matching checkout on the work host. Verify the origin and revision. Prefer the active, established project directory. If no authorized persistent checkout is available, use the host's persistent ~/.local/share/aero-figures/projects/github.com/owner/repo/PROJECT.md. Ignore branch and URL suffixes for identity but record the exact revision separately. For a local read-only root with no GitHub identity use the projects/local path returned by the helper. A temporary clone is never a permanent project home.
4. Multiple candidates require a check of project identity and freshness. Reuse the prior authoritative location. Do not create a second live copy, silently merge conflicting notes or write a separate document for each computer. A registered pointer is local to that host. If the authoritative host is unavailable, disclose this and do not claim synchronization. For a blind trial omit external discovery entirely and use one unique isolated STORE per case.

The optional resolver reports a destination without writing files. Supply only verified arguments. Omit --root for a link alone, omit --github for a project without a GitHub identity. Use --read-only to forbid selecting a new in-tree location. Set STORE to the parent of the returned note. When saving a verified checkout add --github to register its location. Only restore tracking for a confirmed drawing note after verifying its evidence and preserving its current bytes. Keep unrelated files intact. Use a separate temporary draft. Do not register temporary or blind research copies.

```sh
NOTE=$(python3 -B scripts/project_notes.py locate --root "$ROOT" --github "$URL")
STORE=$(dirname "$NOTE")
```

At the start of the next figure, resolve the requested revision, entry, effective configuration and run or known gaps. Check them against the note. For local sources, the optional versioning helper below also checks the hashes of the note, cited files and pinned assets. The canonical note is STORE/PROJECT.md. Always use that same path, including when the project has multiple figures, runs or variants. Record variant differences inside the one account. Never generate per-figure copies. Use a short non-secret scope string. This helper replaces separate pin/check commands when used.

```sh
python3 -B scripts/project_notes.py status "$ROOT" "$STORE" --scope "$SCOPE"
python3 -B scripts/project_notes.py save "$ROOT" "$STORE" --scope "$SCOPE" --note "$DRAFT"
```

On new, establish the account. On revisit, recheck the changed evidence and claims depending on it before updating this same file. For missing or incompatible evidence, use only substantiated claims. On reuse, read the note and verify current intent, new files and the requested figure's specific inputs. Avoid rescanning unrelated modules. Pass --asset for each additional relative file when saving. Use a temporary draft outside the final deliverables. The helper replaces the current document at that stable path and stores the previous bytes as a compressed private backup only. Identical saves are idempotent. If an earlier numbered location is detected, reuse the latest verified record and retain old records as archives. A status of reuse is a byte and scope check only.

Keep each figure's question, choices and layout out of this note. Preserve accepted corrections in subsequent versions. For an isolated package, cite paths and line numbers in that package and label transformed source explicitly. When returning the work, give the owner a direct link to the project account.

## Hand off to one figure
Keep a separate working decision for each figure. After tracing the code and before seeing a draft or a preferred answer, consider every eligible result, including individual cells. Write the question, the quantity the code acts on, and the visible property the audience can follow. Apply the linked subject guide. Record the first choice with exact source, condition, cell, scale, scientific role, its point of contact with the operation, the strongest rival and the visible reason for the choice. A real observed variable may depict the phenomenon without being a literal numerical operand. If none is eligible record why. Keep that choice separate from the actual placement and retain any change with its reason.

Write this decision once in the existing figure plan, outside the reusable note. Use [subject selection](framework-subject.md) and [compose the transition](framework-making.md). A project can justify several figures with different questions. Reuse the project account and change only the question and relevant evidence. Include one statement of what the reader should be able to point to. Keep that sentence off the canvas.

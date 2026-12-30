# Isolating an independent reviewer

Use the host's independent subagent facility when the initial context is clean. If the host injects a task brief, use scripts/isolated_review.py only when a separate local Codex session is available, delegation has been requested or authorized in this context, and the project may be processed by that configured provider. Never use it to bypass restrictions, approvals or data boundaries. It runs a real Codex CLI call, not an offline grading model. Review-only mode never launches another reviewer.

Place the proof in a job directory named exactly as the plan ID. Run the following from the skill directory, supplying the slide PDF only if applicable.

```sh
python3 -B scripts/isolated_review.py /absolute/path/ID /absolute/path/ID/proof/slide.pdf
```

A launch creates a separate workspace, attaches only the de-labelled views, supplies the restored views by neutral numbers and releases the staged evidence only after an initial reading is saved. The review packet, skill and any slide proof are copied. Private concept work stays with the coordinator. For a held-out task use this helper only with an already screened skill and packet. Only stage permitted data. Keep credentials and raw research archives out of the job. Check sessions beside the job for the actual conversation order, the immutable initial reading, and the reviewer identity. Logs are private working records. Do not include raw logs in portable releases. On failure inspect the exact message before retrying. Never substitute a verdict prepared by the author.

The helper returns the scientific report to the job. For explanatory figures, arrange the [second visual review](visual-review.md) separately. Keep its report outside the scientific reader’s workspace until both readings have finished. On a revision the drawing agent must run workflow.py revise with the original target, respond to each required issue, regenerate proof and commission a fresh reader. On pass run the normal release gate on the delivered file. Python cannot guarantee impartiality. A failed or unverified review remains pending.

A reader can finish the report while the client fails to exit. On POSIX the helper can recover a **rejection only** after three silent minutes with a complete matching initial reading, report, required issue and packet. It records transfer.txt. Verify the named reviewer and unmodified files before normal revision. A timeout never grants approval. Where a reader stops before a complete verdict, preserve the files and commission a fresh review.

If the local account cannot use the configured model or inherited context reveals the brief, the optional flag --clean-context before the job argument uses the Codex CLI default context for this child only. Use it only if that default provider and configuration are authorized and no required user configuration is lost. Preserve project restrictions and the workspace sandbox. Never modify the user's global configuration. A startup error before any reading is a failed launch, not an independent verdict or a new round.

For complex visual or scientific comparisons, use the optional --high-effort after --clean-context if present and before the job argument, on a model supporting high reasoning effort. It applies only to that child process. Record changes to the review setup between rounds. Never change acceptance thresholds in response to a rejection.

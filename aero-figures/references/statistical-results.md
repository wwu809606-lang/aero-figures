# Statistical comparisons

Use the `statistics` family for a distribution, paired effect or interval. Read [results.md](results.md) for S03, the only selected statistical reference. Its scope is cumulative error distributions. The alternatives here are design guidance. Find a same-question reference for other tasks. Add `plot` review when an acquisition trace explains the tail.

## Decide what one mark means

Record the quantity, unit, comparison direction, denominator, strata and any weights. Separate the plotted observation from the independent sampling unit. A flight can provide many paired timestamps but only one flight. Pooling frames weights long records more heavily. Report missing readings, method failures and exclusion rules by group. Reconcile the union of observed IDs with the planned roster to catch units absent from both series.

| Reader's question | View and necessary evidence |
|---|---|
| Which units improved? | Join on physical ID within condition. For few units connect each A to its own B, or plot B − A per ID on a linear axis with zero. For many units show the signed differences as a distribution. Label which sign favours B, the tie rule and the number of complete pairs. Keep an adverse change visible. Marginal summaries lose the pairing. |
| How variable are the observations? | Start with individual points for sparse or heavily tied samples. For a box show median, quartile convention, whisker rule and points beyond the whiskers. Retain extremes. If overlaying all observations, avoid double plotting the fliers. Show group sizes. |
| Is there evidence of distinct modes? | Use a violin only for sufficiently sampled continuous data. Show observations or inner quantiles. Specify kernel, bandwidth and width normalization. Check support at physical bounds and vary bandwidth. If a mode disappears or the sample is discrete, prefer points or an empirical step curve. |
| How precisely is a quantity estimated? | Plot the named estimate and its actual interval endpoints. Distinguish SD, SE, confidence, credible and prediction intervals. Give level where applicable, method and independent unit. For paired inference estimate the contrast directly and resample whole independent pairs or clusters together. Overlap of two marginal intervals cannot establish the paired result. Distinguish pointwise from simultaneous bands. |
| What fraction meets a limit? | Use S03 and [result_data.py](../scripts/result_data.py) for unweighted ECDFs. State the origin of the limit and whether equality counts. Report numerator and denominator. For weights or censoring choose and document an appropriate estimator. |

## Choose the main distribution view

For a general comparison, test two readings on the same data. Can the reader locate each group's centre and see its spread? Can they read the fraction beyond a meaningful limit? Give the main axes to the reading the claim depends on. When the claim concerns a distribution, compare alternatives that both preserve variation.

- For location and spread, try aligned observations with a named summary. For local concentration, compare histograms with common bin edges and within-group normalization. Distinguish fraction per bin from density per unit. Check whether shifting the edges changes the apparent peak. Show a fitted curve only with a justified model and matching scale. Mark a documented simulation prediction separately from observations and fits.
- For threshold fractions or rare extremes, try an ECDF first. At print size, check whether the central steps remain separable. If a few extremes compress them, compare a linear detail against the full view. Keep the original denominators and account for observations outside the detail on both sides. Retain an inset only if it resolves a specific reading.

## When the ranking changes

Inspect the curves at common limits and on either side of a reversal. For empirical steps compare the right-continuous values at the pooled distinct errors. A shared plateau alone does not reverse the ordering. Separate the typical error, threshold fraction and worst observed error. Label illustrative limits as such. Avoid selecting a limit after inspection to declare a winner.

If the reader needs to locate failures, retain acquisition order in a companion trace. Use the same method keys and error units, label index versus elapsed time, and preserve gaps. Within each series, the count at or below the limit plus the count above it must recover the same valid denominator. Check that log scaling retains zeros explicitly and leaves the worst event readable. When traces intersect densely, separate aligned axes or show a paired difference alongside the original magnitudes. Keep threshold lines clear of labels.

## Pair audit

Use `experiment.paired` for complete experimental comparisons. For exclusions, directional counts or a per-ID view, stage [paired_results.py](../scripts/paired_results.py) under `inputs/`. Each input supplies (ID, value) rows for one stratum. Use a stable text or numeric ID, preserving leading zeros where meaningful. Text IDs are trimmed. Resolve repeated IDs at the stated unit before joining. Map documented missing codes to None and retain failure reasons in the source log.

```python
from inputs.paired_results import audit_pairs, plot_changes

audit = audit_pairs(rows_a, rows_b)
print(audit.excluded)  # ID and status on each side
print(audit.outcomes(better="lower"))  # for an error magnitude
print(audit.threshold_counts(limits))  # limit, A <= limit, B <= limit, paired n
plot_changes(ax, audit, names=(name_a, name_b), unit=unit)
```

The helper fixes the difference as B − A. Changing `better` affects only the interpretation. The default tie tolerance is zero. Supply any justified absolute tolerance in the original units. Counts and plotting stop on incomplete data unless called with `complete_only=True`. Justify that choice and report exclusions. A complete-case fraction can conceal method failures. The helper estimates no intervals.

## Independent review

First read the print-size and grey proofs without the analysis brief. Identify the comparison, direction, reference line and one counterexample or ambiguous crossing. Then trace one difficult pair by ID after reordering B, reconcile exclusions, and independently recount a threshold including ties. Where relevant recompute an interval or whisker from source, and locate a tail event on the correct trace. Check whether swapping method labels or component columns would change the stated conclusion.

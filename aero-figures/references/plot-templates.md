# Quantitative plot templates

Use [plot_styles.py](../scripts/plot_styles.py) for measured or computed results. Inspect the selected original and caption first. Borrow its comparison and visual cues. Supply every coordinate, condition, estimate, interval and label from the current project. A workflow or apparatus diagram with results excluded cannot contain a miniature performance plot.

## Call from the job

Stage `plot_styles.py` and [aero_style.py](../scripts/aero_style.py) together under `inputs/`. Include both helpers, the data and the reduction script in the job inputs. Use NumPy and Matplotlib 3.10+. Call `setup()` before creating axes. Choose the panel size at publication width, then call the function named by the selected card. Each takes a fresh Axes first and requires `xlabel` and `ylabel` with the physical quantity and any units. The functions leave placement, the key, aligned limits, caption and export to the caller.

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "inputs"))
import aero_style, plot_styles

def draw_validation(ax, observation, predictions, coordinate_label, response_label):
    validate = plot_styles.TEMPLATES["experiment.validation"]
    artists = validate(ax, observation, predictions, xlabel=coordinate_label, ylabel=response_label)
    ax.legend(handles=artists, frameon=False, labelcolor=aero_style.INK)
    return artists
```

For each ordinary series pass a triple `(short_label, x, y)`. A list of triples can use a different grid for each case. Keep names unique. Use real one-dimensional vectors, existing masks or NaN at the actual gaps. Split separate trials. Insert a missing sample only at a documented dropout. The helpers cannot detect unrecorded gaps between adjacent rows, determine the physical units or verify source provenance.

Subtract a common integer clock origin **before** converting absolute timestamps to floats. Document that origin and the time unit. [frame_indices](../scripts/result_data.py) does this internally for two integer vectors and returns signed offsets in the input units. The same module compares integer extrema in their native precision. For plots, empirical distributions, paired differences and thresholds, rebase or rescale values that exceed the exact integer range of float64. Rounded input cannot recover a lost offset. Apply the same transformation to both groups, limits and thresholds.

Use `xscale="log"` or `yscale="log"` only on strictly positive data. Pass physical values once. Defaults are linear. Time and category axes stay linear. Logarithmic display does not change the estimator. Keep zero, sign, genuine extrema and failures visible. Check limits on the full project record, including missing end periods, before setting common limits. A lone curve is black. Where there are several cases the templates combine dark inks with shape or dash cues for up to five trace identities. Split larger comparisons into aligned panels with consistent identities. Box categories use position.

## Carry one key across views

For linked panels, build one key from the **ordered union** of case names before taking subsets. Pass it to `lines`, `scatter`, `convergence`, `history`, `uncertainty` and `validation` as applicable. Omission uses a local key for standalone plots. For scatter, register the observations and let the associated fits inherit their identity. For validation, register the predictions only. The measured symbol then remains consistent even where a candidate prediction is absent.

```python
key = plot_styles.series_key(all_case_names, role="primary")
plot_styles.lines(full_ax, all_cases, key=key, xlabel=coordinate_label, ylabel=response_label)
plot_styles.lines(cut_ax, subset, key=key, xlabel=coordinate_label, ylabel=response_label)
```

The read-only key assigns `colour`, `marker`, `linestyle` and `hollow` by exact name. An absent case leaves its identity reserved. In a panel with just one trace the stroke turns black and retains the selected marker shape and dash. Check one named case across a changed order and a missing series. For dense histories use dashes plus the same key across the record, detail and a separately computed spectrum. For adjacent boxes keep category positions fixed manually when groups are missing.

## Functions and reading tests

All names below are in `plot_styles`. Calls omit the two required axis-label keywords for brevity.

- **plot.lines · J-09C** — `lines(ax, series, markers=True)` returns the line artists. Keep markers on sparse sweeps. For a dense signal `markers=False` still marks isolated observations. Keep a single measured condition as a separate triple. Check the actual x coordinate, direction and value at one turning point.
- **plot.scatter · J-09D** — `scatter(ax, series, fits=None)` returns point and optional fit artists. Supply `fits={observation_name: (fit_name, fit_x, fit_y)}` from a documented model. Observations are unconnected. Each curve shares its case colour. The function checks the outer observed x range and requires each connected fit segment to be strictly monotone in x. Use `parametric=True` only for an explicitly parameterized path whose x may reverse. Verify interior support, masks, model selection and training cases separately. For a transformed view supply the transformed x from the analysis and share the ordinate. If a continuous third variable is decisive, use a separately calibrated scale and labelled key in the job.
- **plot.convergence · J-09A** — `convergence(ax, series, track="raw", yscale="log")` illustrates an explicit positive semilog choice. Specify `track` on every call. Use raw records for reversals. For project-computed incumbents supply `"best-min"` or `"best-max"`. These modes verify monotonicity and use post steps. They never compute a running optimum. Keep increasing iteration, budget or time coordinates per run, separate restarts and mark the real stopping points. Use a wide panel and compare actual budgets. An objective plateau alone cannot establish mesh convergence.
- **plot.box · J-09I** — `box(ax, groups)` takes `[(group_name, raw_values), ...]` and returns group summaries with sample sizes and fliers. Use complete unweighted samples with documented exclusions. The template uses linear-interpolation quartiles on the input scale, a median stroke and whiskers to the extremes within 1.5 IQR of the quartiles. Points beyond remain plus signs even with zero IQR. Check the largest flier and report ties hidden by coincident marks. Prefer observations for sparse groups. These are marginal distributions. See [statistical-results.md](statistical-results.md) for pairing and prevalence.
- **plot.uncertainty · J-09F and N-stat-conv** — see the interval contract below. In the selected primary the bars span minima to maxima across ten trials. The alternate depicts ±1 SD. Neither supplies the project estimator.
- **plot.history · J-09G** — `history(ax, series, detail=(inset_ax, start, stop))` returns one list of artists per axes. Omit `detail` for the full record alone. Supply increasing calibrated times and separate axes with independent time limits. The same samples, gaps and colours appear twice. The detail limits locate the window and its two connectors. Place it beside the record or away from excursions. Check a shared local extreme and any changed ordinate scale. Derive spectra or densities separately from the defined source interval.
- **optimization.pareto · J-08H** — `pareto(ax, x, y, senses=(x_goal, y_goal), feasible=flags)` takes two complete objectives, each goal `"min"` or `"max"`, and a Boolean feasibility vector. It returns a nondomination mask in source order including exact ties. Check one corner against every feasible challenger. Squares are observed nondominated designs, open circles dominated feasible designs, crosses infeasible evaluations. Steps bound the sampled attained region. Only corners marked with squares represent front samples. No theoretical outer bound, smoothed frontier or preferred design is inferred. Keep a separate record of unevaluated or failed designs.
- **experiment.validation · J-11H** — `validation(ax, measured, predictions)` takes one measured triple and a list of prediction triples. It returns measured and model artists. One prediction uses a black stroke with ochre open measurements. Multiple predictions use separate strokes and black measurement symbols. Preserve acquisition order even on a reversing sweep. For a loop plus phase view call twice on the same cycle with the corresponding x arrays, shared response limits and the same key. Mark verified reversals and branch directions separately. Check the phase and size of one adverse deviation. See [experimental-results.md](experimental-results.md) for calibration and [residuals.py](../scripts/residuals.py) for signed errors on matched monotone branches.

## Interval contract

```python
caption_fields = plot_styles.uncertainty(
    ax, [(case_name, coordinate, centre, lower, upper)],
    xlabel=coordinate_label, ylabel=response_label,
    estimate=estimator_name, kind=interval_kind, method=interval_method,
    sample=independent_unit_and_counts, level=probability_level, mode=interval_mode)
```

Supply one five-tuple per case with **absolute endpoint vectors**, including asymmetric limits. Give the independent sample unit and denominator in `sample`, including any variation across x. Identify the estimator, calculation, missing-data treatment and pointwise or simultaneous scope in the returned caption fields and manuscript. Use one definition per call.

- `kind="range"`, `"sd"`, `"se"` or `"quantile"` uses `level=None`. Specify the actual multiplier, quantiles or range in `method`. For `"confidence"`, `"credible"` or `"prediction"` pass the documented probability as a fraction strictly between zero and one. The helper draws the supplied endpoints independently of the estimate.
- `mode="bars"` gives capped vertical limits. Connect centres only with `connect=True` when the intervening relationship is supported. `mode="band"` uses a centre trace and two thin unfilled boundaries at increasing x. An isolated interval gets a capped bar. Both endpoints must be present together or both missing. A reported centre can remain visible at a missing interval. Explain the absence in the caption.
- Independently recompute one interval, compare both ends in data units and distinguish an unavailable interval from a measured zero width. Check that the smallest mark, upper and lower limits, line identities and key remain legible at print size and in grey. Keep black upright text. See [results.md](results.md) for the full review and source checks.

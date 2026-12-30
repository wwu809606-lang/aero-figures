# Experimental results

Start with the physical comparison and independent sampling unit. Read the methods and acquisition log. Verify calibration, the run or subject key, frame, direction, reference area, units, acquisition rate, reduction and censoring. Separate raw measurements, reduced observations, interpolants, analytic predictions, training cases, computations and held-out checks. For standalone results retain units, ticks and identifiable uncertainty. A schematic can omit these only when no quantitative reading is intended. Never present a qualitative replica or digitization as original measurements.

For phase sweeps, control windows, station profiles or spatial error read [results.md](results.md) first. Use its selected colour roles when they apply. The generic colours below are fallback examples. For matched data retain the sample IDs and effect direction, even when a supplementary distribution is useful.

## Match the plot to what the reader must recover

| Reader's question | Starting view and colour job | Reject or repair |
|---|---|---|
| Does a model match the observations? | Discrete dark measured marks with hollow centres where overlaps occur. Prediction as a continuous line. Encode another model with dash as well as hue. If needed add a signed residual on matched support and its zero. | Fitted and independent data pooled, an absent regime interpolated, peak error hidden, offset time bases or test data used in fitting. |
| Where does the response reverse? | A hysteresis loop in acquisition order. Mark branches or time direction, zoom by a registered inset, retain the full range. | Sorting by incidence, pooling upstroke with downstroke, closing an open loop or dropping failed cycles. |
| What changes with phase or location? | Shared scales across aligned time histories, phase cuts or profiles. Match events by the measured trigger, carry symbols across panels and clearly end each trace at the measurement limit. | Different phase origins, arbitrary twin axes, interpolation through a dropout or treating unsampled space as zero. |
| How variable is it? | Mark independent observations, connect only genuine pairs, then overlay the declared estimator and uncertainty. Distinguish repeated samples within one unit. Consider an aligned difference panel or distribution when raw points crowd. | Unexplained ribbons, ambiguous bars, point jitter that invents measurements, hiding negative results, collapsed missing pairs, frames counted as independent flights. |
| Which feature of a flow changes? | Compare identical planes, mask, normalization, coordinate scale and levels. Use a shared zero-centred diverging key for sign and a lightness-ordered scale for speed. Carry an outline, sign or labelled contour into grey. | Per-panel automatic range, invalid vectors filled as fluid, directions rotated, varying quiver length scales or saturation concealing extrema. |
| Is a frequency peak physical? | Identify sampling and frequency units, record length, window, averaging, detrending, sidedness and any normalization. Use common frequency limits, explicitly mark omitted zero on log axes. | Mixing power and amplitude, unsupported precision, unreported smoothing or a peak above the applicable Nyquist limit. |
| Which maneuver produced the trace? | Register flight frame, origin, event and signal on a common time base. Map the same run or condition to the same colour and pattern. Use a shared landmark or marker. | Independent turn trajectories connected as one, a simulated trace styled as an observation, or averaging concealing failed maneuvers. |

## Colour and composition

Reserve colour for one inference within a panel. Use white paper and pure black lettering, ticks and axes. A lone curve is black. For a **model check** use open ochre measurements (#813B00) and a black prediction. With multiple predictions, use open black measured points and distinct dark strokes, starting with solid navy (#113B79) and dashed vermilion (#A32319). Preserve the full prediction roster in a [shared key](plot-templates.md#carry-one-key-across-views) before selecting subsets. For paired conditions vary the point shape together with the ink. Use sparse markers, retaining isolated samples and the decisive extremes.

For ordered data use a calibrated dark magnitude scale from [panel_art.py](../scripts/panel_art.py). For signed deviations use its signed scale and label the neutral reference. Separate sensor identity from magnitude. The `print_palette` entries in [result-styles.json](result-styles.json) apply to new marks and scale stops only. A solid-body colour identifies its contour. Keep the interior clear. For E03 use the black window colour on the boundary of a transparent event window. For S03 apply the full opacity to the method-coloured edges and leave the interior unfilled. State the interval estimator and endpoints. Keep cited originals as supplied.

Read several actual examples. The user's optional local library indexes AIAA #21 (dynamic lift, black points and enlarged peaks), JFM #336 (measured periodic response, fits), #354 (limited measurement extent), #1225 (decay extrema and damping), PRF #505 (conditions tied to symbols), PoF #577 (signed PIV sequence), #583 (speed and masks), Nature #1258 (events tied to traces) and Science #1279 (continuous parameter across flight results). Reuse the communicative feature. Do not inherit ambiguous dual axes, rainbow scales or red/green-only pairs. See the source-linked atlas in ~/.local/share/aero-figures/library/实验结果图/index.html if present. See [Nature figure guidance](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/) and [Error bars](https://www.nature.com/articles/nmeth.2659). The user's embedded Times New Roman is a project choice. Check journal requirements separately for production.

## Implementation and independent checks

Use plot, field or statistics as primary family and list other necessary families under plan.review_families. Copy [experiment.py](../scripts/experiment.py) under `inputs/` in the job. Its `trace` preserves gaps and marks isolated observations. Use `marker=` for the appropriate symbol. `interval` accepts real lower and upper vectors, rejects a lone endpoint, outlines connected intervals and places caps on isolated intervals. Use two missing values for an unavailable interval. A true one-sided bound needs a separately identified mark. [event_band](../scripts/result_data.py) uses a dashed outline at the recorded start and stop. Verify trigger origin, units and clock precision before plotting.

Stage `inputs/experiment.json` describing the actual columns, units, sample unit, calibration, reduction, uncertainty, comparison and mapping. For standalone experimental results run `python3 scripts/experiment.py JOB` before plan and include the manifest in `plan.inputs`. For comma-separated UTF-8 sources declare required columns per file. For each real x–y series give `xy.source`, `xy.x` and `xy.y` in its entry. This allows independent row counts for each mapped pair, including incomplete rows. A mapped pair requires at least one row with both coordinates finite. Without a mapping the checker checks joint presence for two declared columns. With more columns, it can establish individual column coverage only. Check excluded runs, reasons, pairing by physical ID and any analysis subset separately.

For non-tabular field or time records use the original format and supply an independent reader for numerical checks. Document legitimate absence of intervals, such as a single record. The checker cannot establish that the design, uncertainty or source is correct.

Minimal example for metadata, replacing all content with the actual protocol

```json
{
  "sources":["inputs/polar.csv"],
  "columns":{"inputs/polar.csv":["run","alpha_deg","measured_CL","model_CL"]},
  "quantity":"Lift coefficient against measured incidence in degrees",
  "sample_unit":"Independently started sweep, nested within wing specimen",
  "calibration":"Force balance tare removed before each sweep",
  "reduction":"Preserve acquisition order and split at reversal",
  "uncertainty":"One sweep per case, no estimated sampling interval",
  "comparison":"Identical speed and mounting, models evaluated at observed incidences",
  "series":[
    {"name":"Balance","role":"measured","colour":"#813B00","cue":"open circles",
     "xy":{"source":"inputs/polar.csv","x":"alpha_deg","y":"measured_CL"}},
    {"name":"Model","role":"predicted","colour":"#000000","cue":"solid line",
     "xy":{"source":"inputs/polar.csv","x":"alpha_deg","y":"model_CL"}}
  ]
}
```

Hand the reviewer the source and reduction rules only after the anonymous visual reading. Require a source-to-render check of one extreme, one adverse example and a second series at a shared coordinate, or the nearest equivalent in the actual data. Check against the rendered PDF, not solely the arrays. Inspect units, clipping, legend overlap, grayscale, paired membership and acquisition order. State which points are independent and what the interval describes. For a field inspect a pixel location against the physical plane and mask. For a plot inspect the gap and direction at a reversal. Recheck the actual edited file and independent verdict after each substantive change.

Reserve event tallies and pass/fail matrices for results by default. Even without digits they communicate specific outcomes. State its unit in words, preserve losses and failures, separate pooled and stratified groups and test totals against the source. For a design-only diagram show the test setup. An architecture may use an [existing result inset](subfigures.md#existing-results-in-a-framework) to identify what a stage produces or verifies. Do not silently remove essential scale or uncertainty from a quantitative result.

# What must survive a measurement comparison?

Use [experimental-results.md](experimental-results.md) for acquisition checks and [results.md](results.md) for E02–E05. Decide what the reader must recover before allocating a second axis.

| Question | Evidence to keep |
|---|---|
| When or where does the model depart, and in which direction? | Put signed residuals below the observation and prediction with equal plotting width, common horizontal limits and matching coordinate ticks. For adjacent panels repeat the coordinate scale and mark a common event. Show zero, the subtraction order and the unit on each residual axis. Check the first and last samples as well as the interior. |
| How often or how far does it depart? | For bias and spread, use a narrow signed distribution beside the series with zero, sample count, stated quartiles and explicit whisker convention. Retain extremes. For threshold compliance, use a magnitude ECDF with the threshold and denominator. Magnitudes discard direction. Distributions discard timing. Keep a trace when either loss would change the claim. |
| Is a local peak, reversal or lag concealed by overlap? | Keep the full trace. Mark the source bounds and repeat the same samples, gaps, symbols and units in a calibrated enlargement. Show both series and enough context to locate the event. A peak shift needs both peak times. The largest pointwise error alone cannot establish lag. |
| Is the comparison spatial or between trials? | Link the difficult station or registered error field to its exact coordinate and mask. Compare repeated trials by independent ID. A distribution over frames describes that record. It cannot estimate between-flight variability. |

For simultaneous questions, add a compact summary only if it preserves the legibility of the primary comparison. State whether irregular observations count equally or are weighted by duration. Never compare line heights across different units. Report uncertainty or acceptance limits only from a documented source.

## Two measured sweeps

Try both responses on one calibrated axis first. If the question is where the curves turn or how far each test extends, a single overlay may suffice. If the question is how their gap changes and the smallest relevant gap disappears at print size, keep the overlay and add an aligned signed difference with zero, units and subtraction order. Use only common settings for the difference. Keep unmatched observations visible in the overlay. Shared settings alone establish neither paired trials nor the uncertainty of the difference.

On a continuous axis, keep each marker centred on its measured coordinate with its whisker and any connecting line. Try smaller symbols and distinct cap widths before separating crowded intervals into aligned views. At the steepest shared segment, check that the reader can trace both observations to the same setting and see both ends of each interval. Offsetting symbols on a slope can suggest different test speeds even when the caption explains the shift. Side-by-side offsets work for discrete groups with a shared category label.

## Optional calculation

Stage [residuals.py](../scripts/residuals.py) beside [experiment.py](../scripts/experiment.py) in job inputs. Check run, clock origin, frame, units, station, cycle and branch independently. Equal coordinates alone cannot certify those identities. Use calibrated coordinates from each source. Document any prior resampling and retain the native measurements.

```python
import numpy as np
from inputs.residuals import matched_residuals

r = matched_residuals(t_test, test, t_model, estimate)
valid = np.isfinite(r.error)
under = r.extreme_indices("under")
```

Plot `r.x` against `r.error` in full, preserving NaN gaps. Use markers for isolated points. Report valid and missing counts before summarizing. Compare models on common support and disclose exclusions. Call separately for descending incidence with `direction="decreasing"`. Resolve dwell samples by time and track ownership of the turning point. Resolve phase wraps and circular differences separately. The helper performs linear subtraction only.

## Independent reading

At print size, ask the reader to locate an adverse deviation and recover its sign, unit and coordinate without the caption. After the reading, subtract the two source values at that position and check another sign or boundary if present. The adverse side may be underprediction even when a larger positive excursion dominates. Check all ties and missing intervals. Verify series cues against the rendered legend and metadata in colour and grey. If the reader can see scatter but cannot locate a claimed delay, restore the time comparison.

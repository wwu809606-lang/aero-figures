"""Optional signed comparisons on one registered record. Stage beside experiment.py."""
from typing import NamedTuple

import numpy as np

if __package__:
    from .experiment import aligned
else:
    from experiment import aligned


class Residuals(NamedTuple):
    x: np.ndarray
    error: np.ndarray

    def extreme_indices(self, side="absolute"):
        """Return all tied source positions, or none if the requested sign is absent."""
        if side == "absolute":
            score = np.abs(self.error)
        elif side in ("under", "over"):
            score = -self.error if side == "under" else self.error
            if np.nanmax(score) <= 0:
                return np.empty(0, dtype=int)
        else:
            raise ValueError("Choose absolute, under or over")
        return np.flatnonzero(score == np.nanmax(score))


def matched_residuals(measured_x, measured, predicted_x, predicted, *, direction="increasing"):
    """Prediction minus measurement. Pass one run, quantity and monotone branch per call.

    Use calibrated real vectors with identical coordinates. Mark unavailable values
    with masks or NaN on the original grid. No sorting, shifting or interpolation.
    """
    for values in (measured_x, measured, predicted_x, predicted):
        a = np.ma.asarray(values)
        if a.dtype.kind not in "iuf" or (a.dtype.kind == "f" and a.itemsize > 8):
            raise ValueError("Use real vectors supported at float64 precision")
        if a.dtype.kind in "iu" and np.any((a > 2**53) | (a < -(2**53))):
            raise ValueError("Rebase large integers before conversion to float64")

    x, observation = aligned(measured_x, measured)
    xp, estimate = aligned(predicted_x, predicted)
    if not np.isfinite(x).all() or not np.array_equal(x, xp):
        raise ValueError("Require identical finite coordinates in acquisition order")
    if direction not in ("increasing", "decreasing"):
        raise ValueError("Specify increasing or decreasing acquisition order")
    ordered = x[1:] > x[:-1] if direction == "increasing" else x[1:] < x[:-1]
    if not ordered.all():
        raise ValueError("Split reversals and resolve repeated coordinates before comparison")
    with np.errstate(over="raise"):
        try:
            error = estimate - observation
        except FloatingPointError as exc:
            raise ValueError("Residual exceeds float64 range") from exc
    if not np.isfinite(error).any():
        raise ValueError("No jointly observed samples")
    return Residuals(x, error)

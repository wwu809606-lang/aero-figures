"""Optional native-grid probes. Copy into job/inputs for independent rebuilds."""
from typing import NamedTuple

import numpy as np


class SectionExtrema(NamedTuple):
    x: np.ndarray
    y: np.ndarray
    value: np.ndarray
    status: np.ndarray


def _real(values, name):
    a = np.ma.asarray(values)
    if a.dtype.kind not in 'iuf':
        raise ValueError(f'{name} must contain real numbers')
    return a.astype(float).filled(np.nan)


def section_extrema(x, y, field, *, kind, window=None, tie_atol=0.0):
    """Probe each native column of a rectilinear field[y, x] without fitting.

    Use kind='min' or 'max'. The optional open y window must lie on the grid.
    A missing sample anywhere inside the search, a tie within absolute tolerance
    or an endpoint extremum leaves NaN in both y and value. Preserve these gaps.
    """
    x, y = _real(x, 'x'), _real(y, 'y')
    for axis in (x, y):
        if axis.ndim != 1 or not axis.size or not np.isfinite(axis).all():
            raise ValueError('Use finite, unmasked coordinate vectors')
        if not (np.all(np.diff(axis) > 0) or np.all(np.diff(axis) < 0)):
            raise ValueError('Coordinates must be strictly monotone in native order')
    z = _real(field, 'field')
    if z.shape != (len(y), len(x)):
        raise ValueError('Expected a plane indexed by [y, x]')
    if kind not in ('min', 'max'):
        raise ValueError('Choose min or max')
    tol = _real(tie_atol, 'tie_atol')
    if tol.ndim or not np.isfinite(tol) or tol < 0:
        raise ValueError('Use a finite nonnegative scalar tie tolerance')

    if window is not None:
        bounds = _real(window, 'window')
        if bounds.shape != (2,) or not y.min() <= bounds[0] < bounds[1] <= y.max():
            raise ValueError('Specify ordered y limits within native coverage')
        keep = (bounds[0] < y) & (y < bounds[1])
        y, z = y[keep], z[keep]
    if len(y) < 3:
        raise ValueError('Need at least three transverse samples in the search')

    position = np.full(x.size, np.nan)
    value = np.full(x.size, np.nan)
    status = np.full(x.size, 'gap', dtype='U4')
    locate = np.argmin if kind == 'min' else np.argmax
    for j in np.flatnonzero(np.isfinite(z).all(axis=0)):
        column = z[:, j]
        i = locate(column)
        if np.count_nonzero(np.abs(column - column[i]) <= tol) > 1:
            status[j] = 'tie'
        elif i == 0 or i == len(y) - 1:
            status[j] = 'edge'
        else:
            position[j], value[j], status[j] = y[i], column[i], 'ok'
    return SectionExtrema(x, position, value, status)

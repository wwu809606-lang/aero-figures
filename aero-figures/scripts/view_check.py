"""Measure potentially lost distinctions at placement size. See references/view-check.md."""
import numpy as np


def _pairs(points, dim):
    p = np.asarray(points, dtype=float)
    if p.shape[-2:] != (2, dim) or not np.isfinite(p).all() or not p.size:
        raise ValueError(f'Expected finite pairs (..., 2, {dim})')
    return p


def projection(camera, pairs, mm_per_unit):
    """Return projected separation in mm and retained length fraction per 3D pair."""
    p = _pairs(pairs, 3)
    length = np.linalg.norm(p[..., 0, :] - p[..., 1, :], axis=-1)
    if np.any(length == 0) or not np.isfinite(mm_per_unit) or mm_per_unit <= 0:
        raise ValueError('Use distinct 3D positions and a positive physical scale')
    xy, _ = camera.project(p)
    distance = np.linalg.norm(xy[..., 0, :] - xy[..., 1, :], axis=-1)
    return mm_per_unit * distance, distance / length


def plot_gap(ax, pairs, direction=None):
    """Return distances in mm on final Matplotlib axes, accounting for log scales."""
    p = _pairs(pairs, 2)
    if direction not in (None, 'x', 'y'):
        raise ValueError('Select x, y or Euclidean distance (None)')
    ax.figure.canvas.draw()
    xy = ax.transData.transform(p.reshape(-1, 2))
    if not np.isfinite(xy).all() or any(not ax.bbox.contains(*v) for v in xy):
        raise ValueError('Pair outside visible rectangular plot limits')
    delta = (xy.reshape(p.shape)[..., 1, :] - xy.reshape(p.shape)[..., 0, :])
    mm = delta * (25.4 / ax.figure.dpi)
    if direction is None:
        return np.linalg.norm(mm, axis=-1)
    return np.abs(mm[..., 0 if direction == 'x' else 1])

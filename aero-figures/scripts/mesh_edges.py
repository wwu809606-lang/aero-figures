"""Unique edges of a conforming 2-D mesh. Copy into job/inputs when used."""
from typing import NamedTuple

import numpy as np


class MeshEdges(NamedTuple):
    boundary: np.ndarray
    interior: np.ndarray


def _coordinates(values):
    a = np.asanyarray(values)
    if a.dtype.kind not in 'iuf' or np.ma.is_masked(a) or not np.isfinite(a).all():
        raise ValueError('Use finite real coordinates with no masked values')
    return np.asarray(a, dtype=float)


def _visible(segments, limits):
    """Intersect parameter intervals along x and y, including window contacts."""
    lo, hi = limits[::2], limits[1::2]
    p = segments[:, 0]
    d = segments[:, 1] - p
    parallel = d == 0
    outside = parallel & ((p < lo) | (p > hi))
    t0 = np.divide(lo - p, d, out=np.full_like(p, -np.inf), where=~parallel)
    t1 = np.divide(hi - p, d, out=np.full_like(p, np.inf), where=~parallel)
    enter = np.maximum(0, np.minimum(t0, t1).max(axis=1))
    leave = np.minimum(1, np.maximum(t0, t1).min(axis=1))
    return ~outside.any(axis=1) & (enter <= leave)


def mesh_edges(xy, cells, *, viewport=None):
    """Return unique, undirected (n,2) node-ID pairs for one and two incident cells.

    Supply all simple, linear polygons as cyclic zero-based IDs without a closing
    repeat. Mixed sizes and windings are allowed. Supply a conforming mesh with
    shared IDs. This is not a geometric intersection or mesh quality validator.
    A closed (xmin, xmax, ymin, ymax) window filters whole edges after incidence
    counting. Clip to the same axes limits when displaying xy[pairs].
    """
    points = _coordinates(xy)
    if points.ndim != 2 or points.shape[1] != 2 or len(points) < 3:
        raise ValueError('Supply an N by 2 node array')
    if viewport is not None:
        limits = _coordinates(viewport)
        if limits.shape != (4,) or np.any(limits[::2] >= limits[1::2]):
            raise ValueError('Use increasing xmin, xmax, ymin, ymax pairs')

    # Orient each ring counterclockwise. Adjacent cells traverse their edge
    # in opposite directions. A zero balance denotes two incident cells.
    balance = {}
    for cell in cells:
        ids = tuple(cell)
        if len(ids) < 3 or any(isinstance(v, (bool, np.bool_)) or
                               not isinstance(v, (int, np.integer)) or
                               not 0 <= v < len(points) for v in ids):
            raise ValueError('Supply at least three valid integer node IDs per cell')
        if len(set(ids)) != len(ids):
            raise ValueError('Do not repeat vertices in a cell')
        ring = points[list(ids)]
        x, y = (ring - ring[0]).T
        area2 = x[:-1] @ y[1:] - y[:-1] @ x[1:]
        if not np.isfinite(area2) or area2 == 0 or len(set(map(tuple, ring))) != len(ids):
            raise ValueError('Check degenerate cell geometry')
        if area2 < 0:
            ids = ids[::-1]
        for a, b in zip(ids, ids[1:] + ids[:1]):
            key, direction = ((a, b), 1) if a < b else ((b, a), -1)
            if key in balance and balance[key] != -direction:
                raise ValueError('Duplicate, overlapping or non-manifold edge incidence')
            balance[key] = 0 if key in balance else direction

    if not balance:
        raise ValueError('Supply the complete mesh connectivity')
    pairs = np.asarray(list(balance), dtype=np.intp)
    boundary = np.fromiter(balance.values(), dtype=bool)
    if viewport is not None:
        keep = _visible(points[pairs], limits)
        pairs, boundary = pairs[keep], boundary[keep]
    return MeshEdges(pairs[boundary], pairs[~boundary])

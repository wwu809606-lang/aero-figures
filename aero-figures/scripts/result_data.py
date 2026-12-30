"""Optional numerical helpers for figures. Copy into job/inputs for independent rebuilds."""
import numpy as np


def _source(values):
    a = np.ma.asarray(values)
    if a.ndim != 1 or not a.size or a.dtype.kind not in "iuf":
        raise ValueError("Supply one nonempty vector of real numbers")
    if (isinstance(values, (list, tuple)) and a.dtype.kind == "f"
            and any(isinstance(v, (int, np.integer)) and abs(int(v)) > 2**53 for v in values)):
        raise ValueError("Rebase large integers before mixing with floating-point values")
    return a


def vector(values):
    a = _source(values)
    if np.ma.getmaskarray(a).any() or not np.isfinite(a.data).all():
        raise ValueError('Supply one finite nonempty vector. Resolve missing observations explicitly.')
    if ((a.dtype.kind in "iu" and np.any((a.data > 2**53) | (a.data < -(2**53))))
            or (a.dtype.kind == "f" and a.itemsize > 8)):
        raise ValueError("Rebase or rescale values before float64 conversion")
    return a.data.astype(float, copy=False)


def extreme_rows(values, *, eligible=None, mode="max"):
    """Original indices of tied sampled extrema within a single case, before cropping."""
    a = _source(values)
    if a.ndim != 1 or not a.size or mode not in ('min', 'max'):
        raise ValueError('Use one nonempty series and min or max')
    use = np.ones(a.size, dtype=bool) if eligible is None else np.ma.asarray(eligible)
    if use.shape != a.shape or use.dtype.kind != 'b' or np.ma.getmaskarray(use).any():
        raise ValueError('Supply one explicit boolean eligibility flag per row')
    rows = np.flatnonzero(use)
    if not rows.size:
        raise ValueError('No eligible operating points')
    v = a[rows]
    if np.ma.is_masked(v) or not np.isfinite(v.data).all():
        raise ValueError("Resolve missing or nonfinite eligible values")
    v = v.data  # Keep the native integer width for extrema and exact ties.
    target = v.max() if mode == 'max' else v.min()
    return rows[v == target]


def ecdf(errors, *, log=False):
    """Distinct sorted errors and exact right-continuous cumulative proportions, per stratum."""
    a = vector(errors)
    if (a < 0).any():
        raise ValueError('Use nonnegative error magnitudes for S03')
    if log and (a == 0).any():
        raise ValueError('Retain the mass at zero on a linear axis or show it explicitly')
    x, count = np.unique(a, return_counts=True)
    return x, np.cumsum(count)/a.size


def error_curve(ax, errors, *, limits, log=False, **kwargs):
    """Include horizontal tails and the first vertical jump. Supply the same limits per group."""
    x, y = ecdf(errors, log=log)
    lo, hi = vector(limits)
    if lo >= hi or lo > x[0] or hi < x[-1] or (log and lo <= 0):
        raise ValueError('Show the complete distribution over valid limits')
    ax.set_xscale('log' if log else 'linear')
    ax.set(xlim=(lo, hi), ylim=(0, 1))
    return ax.step(np.r_[lo,x,hi], np.r_[0,y,1], where='post', **kwargs)[0]


def frame_indices(recorded, requested, tolerance):
    """Call separately per run after clock calibration. Return indices and signed timing errors."""
    clocks = _source(recorded), _source(requested)
    if all(c.dtype.kind in "iu" and not np.ma.is_masked(c) for c in clocks):
        # Subtract the same integer epoch before conversion, including unsigned clocks.
        origin = int(clocks[0][0])
        t, q = (vector([int(v) - origin for v in c.data]) for c in clocks)
    else:
        t, q = map(vector, clocks)
    if np.any(np.diff(t) <= 0) or np.any(np.diff(q) <= 0):
        raise ValueError('Use strictly increasing times within a run')
    if not np.isfinite(tolerance) or tolerance < 0 or q[0] < t[0] or q[-1] > t[-1]:
        raise ValueError('Check tolerance and measured time support')
    right = np.minimum(np.searchsorted(t, q), len(t)-1)
    left = np.maximum(right-1, 0)
    dl, dr = q-t[left], t[right]-q
    if np.any((left != right) & np.isclose(dl, dr, rtol=1e-12, atol=0)):
        raise ValueError('Ambiguous frame at midpoint. Use a documented tie rule.')
    ix = np.where(dl < dr, left, right)
    dt = t[ix]-q
    if np.any(np.abs(dt) > tolerance) or np.unique(ix).size != ix.size:
        raise ValueError('Out of tolerance or reused frame')
    return ix, dt


def mesh_lines(n, stride, retain=()):
    """Indices for display on a structured grid. Keep endpoints and named grid lines."""
    if any(isinstance(i, (bool,np.bool_)) or not isinstance(i, (int,np.integer)) for i in (n,stride)) or n<2 or stride<1:
        raise ValueError('Use integer node counts and positive display stride')
    saved = list(retain)
    if any(isinstance(i,(bool,np.bool_)) or not isinstance(i,(int,np.integer)) or not 0<=i<n for i in saved):
        raise ValueError('Retained line outside grid')
    return np.unique(np.r_[np.arange(0,n,stride), n-1, np.asarray(saved,dtype=int)])


def event_band(ax, start, stop, *, label, colour='#000000'):
    """Outline a verified event window in the same coordinate system as the plot."""
    a,b = vector([start,stop])
    if a>=b or not isinstance(label,str) or not label.strip():
        raise ValueError('Name the event and check trigger order')
    return ax.axvspan(a,b,facecolor='none',edgecolor=colour,linewidth=.7,
                      linestyle='--',alpha=1,zorder=0,label=label)


def field_levels(planes, limits, intervals, *, centre=None):
    """Create one set of contour boundaries for comparable quantities on masked domains."""
    lo,hi = vector(limits)
    if lo>=hi or type(intervals) is not int or intervals<2:
        raise ValueError('Check contour range and interval count')
    if centre is not None and (not lo<centre<hi or intervals%2):
        raise ValueError('Use an interior physical reference and even interval count')
    count = 0
    for plane in planes:
        a = np.ma.masked_invalid(np.ma.asarray(plane,dtype=float))
        if a.ndim!=2 or not a.count() or a.min()<lo or a.max()>hi:
            raise ValueError('Missing plane or hidden extrema. Check masks and limits.')
        count += 1
    if not count:
        raise ValueError('Supply a plane')
    if centre is None:
        return np.linspace(lo,hi,intervals+1)
    return np.r_[np.linspace(lo,centre,intervals//2+1)[:-1],np.linspace(centre,hi,intervals//2+1)]

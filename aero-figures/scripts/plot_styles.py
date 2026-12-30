"""Project-data plot templates. See references/plot-templates.md for the contracts.

Pass fresh Matplotlib axes after aero_style.setup(). No file I/O, example data,
automatic fitting, smoothing, imputation or default confidence intervals.
"""
from collections.abc import Mapping
from types import MappingProxyType
from typing import NamedTuple

import numpy as np
from matplotlib.cbook import boxplot_stats

if __package__:
    from .aero_style import INK, series_colours
else:
    from aero_style import INK, series_colours


_MARKS = ("o", "s", "^", "D", "v")
_DASH = ("-", "--", "-.", ":", (0, (5, 2, 1, 2, 1, 2)))


def _label(text):
    if not isinstance(text, str) or not text.strip() or text.strip().startswith("_"):
        raise ValueError("Supply a visible label")
    return text.strip()


def _unique(names):
    if not names or len({name.casefold() for name in names}) != len(names):
        raise ValueError("Supply distinct series labels")


class _Mark(NamedTuple):
    colour: str
    marker: str
    linestyle: object
    hollow: bool


def series_key(names, role="primary"):
    """Bind the full ordered roster to dark inks, markers and dashes once."""
    if isinstance(names, (str, set, frozenset)):
        raise ValueError("Supply an ordered sequence of names")
    names = [_label(name) for name in names]
    _unique(names)
    inks = series_colours(len(names), role)
    return MappingProxyType({name: _Mark(inks[i], _MARKS[i], _DASH[i], bool(i % 2))
                             for i, name in enumerate(names)})


def _bind(rows, key, role, *, measured=False):
    if key is None:
        return series_key([r[0] for r in rows], role)
    if not isinstance(key, Mapping) or not all(isinstance(key.get(r[0]), _Mark) for r in rows):
        raise ValueError("Include every displayed identity in the shared series_key")
    if len(rows) == 1 and not measured:
        name = rows[0][0]
        return {name: key[name]._replace(colour=INK)}
    return key


def _vector(values, scale, *, complete=False):
    raw = np.ma.asarray(values)
    if (raw.ndim != 1 or not raw.size or raw.dtype.kind not in "iuf"
            or (raw.dtype.kind == "f" and raw.itemsize > 8)):
        raise ValueError("Use nonempty real vectors, with masks or NaN for gaps")
    if ((raw.dtype.kind in "iu" and np.any((raw > 2**53) | (raw < -(2**53))))
            or (isinstance(values, (list, tuple)) and raw.dtype.kind == "f" and
                any(isinstance(v, (int, np.integer)) and abs(int(v)) > 2**53 for v in values))):
        raise ValueError("Rebase large coordinates before conversion to float64")
    v = raw.astype(float).filled(np.nan)
    if np.isinf(v).any() or (complete and np.isnan(v).any()):
        raise ValueError("Resolve nonfinite values in the source record")
    if scale not in ("linear", "log") or (scale == "log" and np.any(v <= 0)):
        raise ValueError("Choose linear or log. A log axis requires strictly positive values")
    return v


def _rows(series, xscale, yscale, *, bounds=False):
    rows = []
    for row in series:
        if len(row) != (5 if bounds else 3):
            raise ValueError("Supply (label, x, y) and both endpoints for intervals")
        name, xs, *ys = row
        x = _vector(xs, xscale)
        y = [_vector(v, yscale) for v in ys]
        if any(v.shape != x.shape for v in y) or not (np.isfinite(x) & np.isfinite(y[0])).any():
            raise ValueError("Require aligned vectors with at least one observed pair")
        rows.append((_label(name), x, *y))
    _unique([r[0] for r in rows])
    return rows


def _axes(ax, xlabel, ylabel, xscale, yscale):
    xname, yname = _label(xlabel), _label(ylabel)
    ax.set_xscale(xscale)
    ax.set_yscale(yscale)
    ax.set_xlabel(xname, color=INK, fontstyle="normal")
    ax.set_ylabel(yname, color=INK, fontstyle="normal")
    ax.tick_params(direction="in", colors=INK, width=.6, length=3, labelsize=8)
    ax.grid(False)


def _ordered(x):
    if not np.isfinite(x).all() or not (x[1:] > x[:-1]).all():
        raise ValueError("Require increasing coordinates. Keep gaps in the dependent variable")


def _singletons(good):
    return good & ~np.r_[False, good[:-1]] & ~np.r_[good[1:], False]


def _draw(ax, row, mark, mode, *, steps=False, width=1.1):
    name, x, y = row
    style = dict(label=name, color=mark.colour, linewidth=width, linestyle=mark.linestyle,
                 drawstyle="steps-post" if steps else "default", zorder=3)
    if mode == "points":
        style.update(linestyle="none", zorder=4)
    # An isolated finite value otherwise vanishes between two missing runs.
    good = np.isfinite(x) & np.isfinite(y)
    isolated = np.flatnonzero(_singletons(good))
    if isolated.size == good.sum():
        style["linestyle"] = "none"
    if mode in ("both", "points") or (mode == "curve" and isolated.size):
        style.update(marker=mark.marker, markeredgecolor=mark.colour, markeredgewidth=.8,
                     markersize=3.6, markerfacecolor="white" if mode == "points" or mark.hollow else mark.colour)
        if mode == "curve":
            style["markevery"] = isolated.tolist()
    if steps:
        # A post step would otherwise extend to the next missing ordinate.
        x = np.where(good, x, np.nan)
    return ax.plot(x, y, **style)[0]


def _record_extent(ax, rows):
    # Retain the calibrated time or budget span even with a failed first/last sample.
    for _, x, y in rows:
        if not np.isfinite(y[[0, -1]]).all():
            ax.update_datalim(((x[0], np.nanmin(y)), (x[-1], np.nanmax(y))), updatey=False)


def lines(ax, series, *, xlabel, ylabel, xscale="linear", yscale="linear", markers=True, key=None):
    """J-09C. Preserve sample order, gaps, single points and separate supports."""
    rows = _rows(series, xscale, yscale)
    marks = _bind(rows, key, "primary")
    _axes(ax, xlabel, ylabel, xscale, yscale)
    return [_draw(ax, r, marks[r[0]], "both" if markers else "curve") for r in rows]


def scatter(ax, series, *, xlabel, ylabel, fits=None, xscale="linear", yscale="linear",
            key=None, parametric=False):
    """J-09D. Map an observation label to its independently supplied fit triple."""
    rows = _rows(series, xscale, yscale)
    marks = _bind(rows, key, "statistics")
    fits = {} if fits is None else fits
    if set(fits) - {r[0] for r in rows}:
        raise ValueError("Associate each fit with an observed series")
    checked = {}
    for name, x, y in rows:
        if name not in fits:
            continue
        fit, = _rows([fits[name]], xscale, yscale)
        _, u, v = fit
        support = x[np.isfinite(x) & np.isfinite(y)]
        use = np.isfinite(u) & np.isfinite(v)
        if (not (use[1:] & use[:-1]).any() or u[use].min() < support.min()
                or u[use].max() > support.max()):
            raise ValueError("Supply a connected fit on measured support. Show extrapolation separately")
        if parametric is not True:
            starts = np.flatnonzero(use & ~np.r_[False, use[:-1]])
            ends = np.flatnonzero(use & ~np.r_[use[1:], False]) + 1
            for start, end in zip(starts, ends):
                branch = u[start:end]
                if not ((branch[1:] > branch[:-1]).all() or (branch[1:] < branch[:-1]).all()):
                    raise ValueError("Use a monotone fit grid per segment or identify a parametric path")
        checked[name] = fit
    _unique([r[0] for r in rows + list(checked.values())])
    _axes(ax, xlabel, ylabel, xscale, yscale)
    artists = []
    for row in rows:
        artists.append(_draw(ax, row, marks[row[0]], "points"))
        if row[0] in checked:
            artists.append(_draw(ax, checked[row[0]], marks[row[0]], "curve"))
    return artists


def convergence(ax, series, *, xlabel, ylabel, track, xscale="linear", yscale="linear", key=None):
    """J-09A. Plot raw objectives or already computed incumbent histories."""
    if track not in ("raw", "best-min", "best-max"):
        raise ValueError("Specify raw, best-min or best-max")
    rows = _rows(series, xscale, yscale)
    marks = _bind(rows, key, "primary")
    for _, x, y in rows:
        _ordered(x)
        v = y[np.isfinite(y)]
        if ((track == "best-min" and (v[1:] > v[:-1]).any())
                or (track == "best-max" and (v[1:] < v[:-1]).any())):
            raise ValueError("Incumbent reversed. Check restarts, feasibility or use raw")
    _axes(ax, xlabel, ylabel, xscale, yscale)
    _record_extent(ax, rows)
    return [_draw(ax, r, marks[r[0]], "both", steps=track != "raw") for r in rows]


def box(ax, groups, *, xlabel, ylabel, yscale="linear"):
    """J-09I. Unweighted, linear quartiles on the source scale, 1.5 IQR fences."""
    names, samples = [], []
    for name, values in groups:
        names.append(_label(name))
        samples.append(_vector(values, yscale, complete=True))
    _unique(names)
    outline, accent = series_colours(2, "primary") if len(names) > 1 else (INK, INK)
    stats = []
    for label, values in zip(names, samples):
        summary, = boxplot_stats(values, whis=1.5, autorange=False)
        stats.append(dict(label=label, n=values.size, **{k: summary[k] for k in
                          ("q1", "med", "q3", "whislo", "whishi", "fliers")}))
    _axes(ax, xlabel, ylabel, "linear", yscale)
    ax.bxp(stats, widths=.54, patch_artist=False, showfliers=True, shownotches=False,
           manage_ticks=False, boxprops=dict(color=outline, linewidth=.9),
           whiskerprops=dict(color=INK, linestyle="--", linewidth=.75),
           capprops=dict(color=INK, linewidth=.8), medianprops=dict(color=accent, linewidth=1.1),
           flierprops=dict(marker="+", markeredgecolor=accent, markersize=4.5, markeredgewidth=.85))
    ax.set_xticks(range(1, len(stats) + 1), [f"{s['label']}\n(n={s['n']})" for s in stats])
    return stats


def uncertainty(ax, series, *, xlabel, ylabel, estimate, kind, sample, method,
                level=None, mode="bars", connect=False, xscale="linear", yscale="linear", key=None):
    """J-09F / N-stat-conv. Plot actual lower and upper endpoints, never guessed widths."""
    probabilistic = ("confidence", "credible", "prediction")
    if kind not in (*probabilistic, "range", "sd", "se", "quantile"):
        raise ValueError("Name the type of interval")
    if kind in probabilistic:
        if not isinstance(level, (int, float, np.floating)) or not 0 < level < 1:
            raise ValueError("Give the probability level as a fraction")
    elif level is not None:
        raise ValueError("Supply a probability level only for confidence, credible or prediction intervals")
    if mode not in ("bars", "band"):
        raise ValueError("Choose capped bars or an outlined band")
    caption = dict(estimate=_label(estimate), kind=kind, sample=_label(sample),
                   method=_label(method), level=level)
    rows = _rows(series, xscale, yscale, bounds=True)
    marks = _bind(rows, key, "statistics")
    for _, x, centre, lo, hi in rows:
        present = np.isfinite(lo)
        if (not present.any() or not np.array_equal(present, np.isfinite(hi))
                or not np.isfinite(x[present]).all() or not np.isfinite(centre[present]).all()
                or (lo > hi).any()):
            raise ValueError("Require complete ordered bounds at observed points")
        if kind in ("range", "sd", "se") and ((centre < lo) | (centre > hi)).any():
            raise ValueError("Estimate outside the declared range or spread")
        if mode == "band":
            _ordered(x)
    _axes(ax, xlabel, ylabel, xscale, yscale)
    for name, x, centre, lo, hi in rows:
        mark = marks[name]
        colour = mark.colour
        use = np.isfinite(lo)
        if mode == "band":
            use = _singletons(use)
            for edge in (lo, hi):
                _draw(ax, ("_nolegend_", x, edge), mark, "edge", width=.6)
        if use.any():
            ax.vlines(x[use], lo[use], hi[use], colors=colour, linewidth=.8, zorder=2)
            for edge in (lo, hi):
                ax.plot(x[use], edge[use], linestyle="none", color=colour, marker="_",
                        markersize=5, markeredgewidth=.8, zorder=2)
        centre_mode = "curve" if mode == "band" else ("both" if connect else "points")
        _draw(ax, (name, x, centre), mark, centre_mode)
    return caption


def history(ax, series, *, xlabel, ylabel, detail=None, yscale="linear", key=None):
    """J-09G. Optional (inset_axes, start, stop) magnifies the same record in time."""
    rows = _rows(series, "linear", yscale)
    marks = _bind(rows, key, "control")
    for _, time, _ in rows:
        _ordered(time)
    targets = [ax]
    if detail is not None:
        inset, start, stop = detail
        start, stop = _vector([start, stop], "linear", complete=True)
        if inset is ax or ax.get_shared_x_axes().joined(ax, inset):
            raise ValueError("The detail needs independent x limits")
        if (start >= stop or start < min(r[1][0] for r in rows)
                or stop > max(r[1][-1] for r in rows)
                or not any(np.count_nonzero((x >= start) & (x <= stop) & np.isfinite(y)) >= 2
                           for _, x, y in rows)):
            raise ValueError("Choose an observed detail with at least two samples in one run")
        targets.append(inset)
    traces = []
    for target in targets:
        _axes(target, xlabel, ylabel, "linear", yscale)
        _record_extent(target, rows)
        traces.append([_draw(target, r, marks[r[0]], "curve") for r in rows])
    if detail is not None:
        inset.set_xlim(start, stop)
        ax.indicate_inset_zoom(inset, edgecolor=INK, facecolor="none", alpha=1, linewidth=.65)
    return traces


def pareto(ax, x, y, *, xlabel, ylabel, senses, feasible, xscale="linear", yscale="linear"):
    """J-08H. Two-objective sampled dominance only. Return the full source-order mask."""
    if len(senses) != 2 or any(s not in ("min", "max") for s in senses):
        raise ValueError("Specify min or max on each objective")
    x, y = _vector(x, xscale, complete=True), _vector(y, yscale, complete=True)
    valid = np.ma.asarray(feasible)
    if (x.shape != y.shape or valid.shape != x.shape or valid.dtype.kind != "b"
            or np.ma.is_masked(valid) or not valid.any()):
        raise ValueError("Require aligned Boolean feasibility with a feasible design")
    valid = valid.data
    u, v = (x if senses[0] == "min" else -x), (y if senses[1] == "min" else -y)
    front = np.zeros(x.shape, dtype=bool)
    best_y, best_x = np.inf, None
    for j in np.lexsort((v, u)):
        if valid[j] and (v[j] < best_y or (v[j] == best_y and u[j] == best_x)):
            front[j] = True
            best_y, best_x = v[j], u[j]
    dominated = valid & ~front
    _axes(ax, f"{_label(xlabel)} ({senses[0]})", f"{_label(ylabel)} ({senses[1]})", xscale, yscale)
    navy, red = series_colours(2, "primary")
    if (~valid).any():
        ax.plot(x[~valid], y[~valid], color=INK, linestyle="none", marker="x",
                markersize=4, label="Infeasible")
    if dominated.any():
        ax.plot(x[dominated], y[dominated], color=navy, linestyle="none", marker="o",
                markerfacecolor="white", markersize=3.6, label="Dominated")
    idx = np.flatnonzero(front)
    idx = idx[np.argsort(x[idx], kind="stable")]
    ax.step(x[idx], y[idx], where="post" if senses[0] == "min" else "pre",
            color=red if (~front).any() else INK, marker="s", markersize=3.8,
            linewidth=1, label="Nondominated", zorder=4)
    return front


def validation(ax, measured, predictions, *, xlabel, ylabel, xscale="linear", yscale="linear", key=None):
    """J-11H. Experimental symbols and predictions retain their own sampling order."""
    obs, = _rows([measured], xscale, yscale)
    models = _rows(predictions, xscale, yscale)
    _unique([obs[0]] + [r[0] for r in models])
    marks = _bind(models, key, "primary", measured=True)
    if obs[0] in marks:
        raise ValueError("Keep measured data separate from the prediction key")
    colour = series_colours(2, "experiment")[1] if len(marks) == 1 else INK
    point = _Mark(colour, "o", "none", True)
    _axes(ax, xlabel, ylabel, xscale, yscale)
    return [_draw(ax, obs, point, "points")] + [_draw(ax, r, marks[r[0]], "curve") for r in models]


TEMPLATES = {
    "optimization.pareto": pareto,
    "plot.lines": lines,
    "plot.scatter": scatter,
    "plot.convergence": convergence,
    "plot.box": box,
    "plot.uncertainty": uncertainty,
    "plot.history": history,
    "experiment.validation": validation,
}

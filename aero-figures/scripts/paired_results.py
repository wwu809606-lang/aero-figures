"""Audit two ID series before making paired comparisons. Stage under job/inputs."""
from dataclasses import dataclass
import numpy as np


def _number(value):
    if isinstance(value, (bool, np.bool_)) or not np.isscalar(value):
        raise ValueError("Use one numeric value per observation")
    if isinstance(value, str) and value.strip().lstrip('+-').isdigit():
        value = int(value)
    if ((isinstance(value, (int, np.integer)) and abs(int(value)) > 2**53)
            or (isinstance(value, np.floating) and value.itemsize > 8)):
        raise ValueError("Rebase or rescale both groups and thresholds before float64 conversion")
    return float(value)


def _records(rows):
    records = {}
    for key, value in rows:
        if isinstance(key, str):
            key = key.strip()
            if key.casefold() in {"", "nan", "n/a", "null", "none", "<na>"}:
                raise ValueError("Missing ID")
        elif (isinstance(key, (bool, np.bool_)) or
              not isinstance(key, (int, float, np.integer, np.floating)) or
              not np.isfinite(key)):
            raise ValueError("Supply text or finite numeric IDs")
        if key in records:
            raise ValueError(f"Duplicate ID {key!r}. Resolve replicates first.")
        if value is None or np.ma.is_masked(value):
            value = np.nan
        else:
            value = _number(value)
        records[key] = value
    return records


def _status(records, key):
    if key not in records:
        return "absent"
    if np.isnan(records[key]):
        return "missing"
    return "valid" if np.isfinite(records[key]) else "nonfinite"


@dataclass(frozen=True)
class PairAudit:
    """Complete rows (ID, A, B, B-A) and excluded rows (ID, A status, B status)."""
    pairs: tuple
    excluded: tuple

    def _complete(self, complete_only):
        if self.excluded and complete_only is not True:
            raise ValueError("Inspect excluded IDs and justify complete_only=True")
        if not self.pairs:
            raise ValueError("No complete pairs")
        return np.array([row[1:] for row in self.pairs]).T

    def outcomes(self, *, better, tolerance=0., complete_only=False):
        """Count B outcomes on the original scale. The tie band is inclusive."""
        if better not in ("lower", "higher"):
            raise ValueError("Specify better='lower' or 'higher'")
        tolerance = _number(tolerance)
        if not np.isfinite(tolerance) or tolerance < 0:
            raise ValueError("Use a finite nonnegative tolerance")
        delta = self._complete(complete_only)[2]
        gain = delta if better == "higher" else -delta
        return dict(better=int(np.count_nonzero(gain > tolerance)),
                    tied=int(np.count_nonzero(abs(gain) <= tolerance)),
                    worse=int(np.count_nonzero(gain < -tolerance)))

    def threshold_counts(self, thresholds, *, complete_only=False):
        """For each supplied limit return (limit, A <= limit, B <= limit, paired n)."""
        a, b, _ = self._complete(complete_only)
        limits = np.ma.asarray(thresholds, dtype=object)
        if limits.ndim != 1 or not limits.size or np.ma.is_masked(limits):
            raise ValueError("Provide finite thresholds")
        limits = [_number(t) for t in limits.data]
        if not np.isfinite(limits).all():
            raise ValueError("Provide finite thresholds")
        return [(float(t), int(np.count_nonzero(a <= t)), int(np.count_nonzero(b <= t)), a.size)
                for t in limits]


def audit_pairs(a, b):
    """Join two iterables of (ID, value) within one stratum. Retain A order."""
    a, b = _records(a), _records(b)
    pairs, excluded = [], []
    for key in dict.fromkeys((*a, *b)):
        left, right = _status(a, key), _status(b, key)
        if left == right == "valid":
            delta = b[key] - a[key]
            if not np.isfinite(delta):
                raise ValueError(f"Difference overflow for {key!r}. Rescale values.")
            pairs.append((key, a[key], b[key], delta))
        else:
            excluded.append((key, left, right))
    return PairAudit(tuple(pairs), tuple(excluded))


def plot_changes(ax, audit, *, names, unit, complete_only=False, **kwargs):
    """One point per complete ID on a Matplotlib Axes. Use for short lists."""
    if (isinstance(names, str) or len(names) != 2 or names[0] == names[1]
            or any(not isinstance(s, str) or not s.strip() for s in (*names, unit))):
        raise ValueError("Supply two distinct method names and a unit")
    delta = audit._complete(complete_only)[2]
    labels = [str(row[0]) for row in audit.pairs]
    if len(set(labels)) != len(labels):
        raise ValueError("Resolve ambiguous display IDs")
    y = np.arange(delta.size)
    ax.set_xscale("linear")
    ax.axvline(0, color="#000000", lw=0.7, ls=":", zorder=0)
    ax.set_yticks(y, labels)
    ax.set_xlabel(f"{names[1]} − {names[0]} ({unit})")
    if not {'color', 'c', 'facecolors', 'facecolor', 'fc'} & kwargs.keys():
        kwargs['color'] = '#000000'
    return ax.scatter(delta, y, **kwargs)

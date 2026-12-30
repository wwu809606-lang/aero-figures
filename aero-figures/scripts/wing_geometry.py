"""Analytic NACA 00xx half-wing geometry and orthographic projection for figures.

Right-handed coordinates: +x downstream, +y up, +z from root to tip.
Use the same length unit for all inputs and equal aspect for the projected
plot. The wing is rectangular, untwisted and unswept with a planar tip.
No flow data, mesh, rounded tip or hidden-surface removal is implied.

    wing = half_wing(span=span, chord=chord, thickness=t_over_c, alpha_deg=incidence_deg)
    camera = Camera(eye=(-1, 1, 1))
    xy, depth = camera.project(wing)
    tip_outline = xy[-1]
    axis_segments = camera.axes(origin=(0, 0, 0), length=0.3)
"""

import numpy as np


def _count(value, minimum):
    if not isinstance(value, (int, np.integer)) or value < minimum:
        raise ValueError(f"Expected an integer sample count of at least {minimum}")


def section(z, *, thickness, alpha_deg, chord, n_chord=101):
    """Sample one closed perimeter at z, with the leading edge at (0, 0, z).

    thickness is nominal t/c (0.15 for 0015). The four-digit polynomial
    (https://www.pdas.com/naca456thick4.html) is modified for a sharp trailing
    edge by replacing -0.1015 with -0.1036 inside the 5*t/c factor. Use the
    source coordinates instead when exact experimental or CFD geometry matters.

    Positive incidence rotates the chord toward -y about the leading edge.
    Each side has n_chord cosine-spaced samples including both endpoints.
    The (2*n_chord-1, 3) array runs from the trailing edge along the upper
    side to the nose at index n_chord-1, then back along the lower side.
    """
    _count(n_chord, 3)
    if not np.isfinite([z, thickness, alpha_deg, chord]).all():
        raise ValueError("Section parameters must be finite")
    if chord <= 0 or not 0 < thickness < 1:
        raise ValueError("Use a positive chord and a thickness fraction in (0, 1)")

    u = (1 - np.cos(np.linspace(0, np.pi, n_chord))) / 2
    h = 5 * thickness * (0.2969 * np.sqrt(u) - 0.1260 * u
                         - 0.3516 * u**2 + 0.2843 * u**3 - 0.1036 * u**4)
    h[-1] = 0.0  # Exact closure even with polynomial roundoff.
    x = chord * np.r_[u[::-1], u[1:]]
    y = chord * np.r_[h[::-1], -h[1:]]
    angle = np.deg2rad(alpha_deg)
    c, s = np.cos(angle), np.sin(angle)
    return np.column_stack((c*x + s*y, -s*x + c*y, np.full_like(x, z)))


def half_wing(*, thickness, alpha_deg, span, chord,
              n_chord=101, n_span=21):
    """Return (n_span, 2*n_chord-1, 3) surface coordinates.

    span is the root-to-tip distance (half the full span). Stations run
    uniformly from z=0 to z=span inclusive. The first and last rings bound
    the end faces. Interior points of the faces are omitted.
    """
    _count(n_span, 2)
    if not np.isfinite(span) or span <= 0:
        raise ValueError("Use a finite positive root-to-tip span")
    root = section(0, thickness=thickness, alpha_deg=alpha_deg,
                   chord=chord, n_chord=n_chord)
    points = np.broadcast_to(root, (n_span, *root.shape)).copy()
    points[..., 2] = np.linspace(0, span, n_span)[:, None]
    return points


def _unit(vector):
    v = np.asarray(vector, dtype=float)
    if v.shape != (3,) or not np.isfinite(v).all() or not v.any():
        raise ValueError("Use a finite nonzero three-component direction")
    v = v / np.abs(v).max()
    return v / np.linalg.norm(v)


class Camera:
    """Parallel view of the world origin from the direction eye.

    The projected up hint defines image vertical. Right, up and toward
    form a right-handed orthonormal basis. Eye distance has no effect.
    """

    def __init__(self, eye=(-1, 1, 1), up=(0, 1, 0)):
        self.toward = _unit(eye)
        right = np.cross(_unit(up), self.toward)
        if np.linalg.norm(right) < 1e-12:
            raise ValueError("Choose an up vector independent of eye")
        self.right = _unit(right)
        self.up = np.cross(self.toward, self.right)

    def project(self, points):
        """Map (..., 3) to (image coordinates (..., 2), signed depth (...,)).

        Both image coordinates retain the original length unit. A larger
        depth means nearer the viewer. Oblique lines are foreshortened.
        """
        p = np.asarray(points, dtype=float)
        if p.shape[-1:] != (3,) or not np.isfinite(p).all():
            raise ValueError("Expected finite points with final dimension 3")
        return p @ np.stack((self.right, self.up), axis=1), p @ self.toward

    def axes(self, origin=(0, 0, 0), length=1.0):
        """Return (3, 2, 2) projected start/end pairs along +x, +y, +z.

        length is measured in 3-D. An axis along the sightline vanishes.
        """
        origin = np.asarray(origin, dtype=float)
        if origin.shape != (3,) or not np.isfinite(length) or length <= 0:
            raise ValueError("Use a 3-D origin and a positive finite length")
        starts = np.broadcast_to(origin, (3, 3))
        ends = starts + length * np.eye(3)
        return self.project(np.stack((starts, ends), axis=1))[0]

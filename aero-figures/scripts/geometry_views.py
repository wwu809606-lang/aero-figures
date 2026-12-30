"""Editable project geometry. See references/geometry-templates.md before use.

No built-in specimen, fitted surface, hidden-line algorithm or inferred topology.
All views return projected landmarks in input length units for registration.
"""
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

import numpy as np

from aero_style import INK, NAVY, RUST
from panel_art import section
from wing_geometry import Camera

_MM_PER_PT = 25.4 / 72
_MARKER_PT = 3.4
_RIM_PT = .8
_END_PT = .9


class Source(NamedTuple):
    path: object   # Staged geometry file or manifest of the geometry inputs
    locator: str   # Revision, object and rows or generation procedure
    units: str
    frame: str
    digest: str = ''  # Optional SHA-256 from the staged input lock


class Profile(NamedTuple):
    points: object     # Ordered N x 2 section or N x 3 station
    leading: int       # Source vertex index
    trailing: object   # Sharp vertex or explicit (upper, lower) pair defining mid-gap


def _source(src):
    if not isinstance(src, Source) or not all(isinstance(s, str) and s.strip() for s in src[1:4]):
        raise ValueError('Identify the project file, locator, length unit and coordinate frame')
    if not isinstance(src.path, (str, Path)) or not Path(src.path).is_file() or not Path(src.path).stat().st_size:
        raise ValueError('Supply a nonempty staged geometry file or source manifest')
    path = Path(src.path).resolve()
    if path.name.lower() in {'wing_geometry.py','geometry_views.py','panel_art.py','aero_style.py','plot_styles.py','field_views.py'}:
        raise ValueError('Supply the actual project geometry or a case-specific manifest, never a drawing helper')
    if path.name.lower() == 'skill.md' or path.suffix.lower() in {
            '.png', '.jpg', '.jpeg', '.webp', '.gif', '.tiff', '.tif', '.pdf', '.svg'}:
        raise ValueError('Use extracted geometry or the project manifest, not a guide or illustration')
    if src.digest != '':
        checksum = sha256()
        with path.open('rb') as f:
            for block in iter(lambda: f.read(1024**2), b''):
                checksum.update(block)
        if checksum.hexdigest() != src.digest:
            raise ValueError('Geometry input differs from its registered digest')


def _real(data):
    a = np.asanyarray(data)
    if not a.size or a.dtype.kind not in 'fiu' or np.ma.is_masked(a) or not np.isfinite(a).all():
        raise ValueError('Supply finite real project coordinates without missing values')
    return np.asarray(a, dtype=float)


def _points(data, dim, count=1):
    p = _real(data)
    if p.ndim != 2 or p.shape[1] != dim or len(p) < count:
        raise ValueError(f'Expected at least {count} points with {dim} coordinates each')
    return p


def _ids(data, n):
    ids = np.asanyarray(data)
    if (not ids.size or ids.dtype.kind not in 'iu' or np.ma.is_masked(ids)
            or ids.min() < 0 or ids.max() >= n):
        raise ValueError('Use valid zero-based source vertex indices')
    return np.asarray(ids, dtype=int)


def _profile(profile, dim):
    if not isinstance(profile, Profile):
        raise ValueError('Use a Profile with explicit leading and trailing edge indices')
    p = _points(profile.points, dim, 3)
    i, j = (_ids(x, len(p)) for x in profile[1:])
    if i.ndim or j.shape not in ((), (2,)) or np.any(np.all(p[j] == p[i], axis=-1)):
        raise ValueError('Identify one nose and a distinct trailing edge or mid-gap pair')
    closed = np.array_equal(p[0], p[-1])
    if not closed and (not j.ndim or set(j) != {0, len(p)-1}):
        raise ValueError('An open section must run from one real trailing lip to the other')
    le, te = p[i], p[j].reshape(-1, dim).mean(axis=0)
    if te[0] <= le[0] or np.linalg.matrix_rank(p[:, :2] - le[:2]) < 2:
        raise ValueError('Check the edge landmarks, downstream +x and resolved thickness')
    if dim == 3 and np.ptp(p[:, 2]) != 0:
        raise ValueError('Use sections in parallel planes of constant span coordinate z')
    if j.ndim:
        dx, dy = (te - le)[:2]
        gap = p[j[0], :2] - p[j[1], :2]
        if gap @ [-dy, dx] <= 0:
            raise ValueError('Use distinct lips in upper, lower order along the local chord normal')
    return p, np.stack((le, te))


def _thickness(p, profile, thickness):
    """Classify branches by wall traversal, even on strongly cambered sections."""
    rows = _ids(thickness, len(p))
    if rows.shape != (2,) or np.array_equal(*p[rows]):
        raise ValueError('Identify two distinct endpoints of the source thickness segment')
    period = len(p) - int(np.array_equal(p[0], p[-1]))
    # Walk from the nose round the perimeter. A sharp vertex belongs to neither side.
    order = (np.arange(len(p)) - int(profile.leading)) % period
    te = order[np.atleast_1d(profile.trailing)]
    lower, upper = sorted(order[rows])
    if not (0 < lower <= te.min() <= te.max() <= upper) or (
            len(te) == 1 and te[0] in (lower, upper)):
        raise ValueError('Thickness must connect opposite surface branches at the chosen station')
    return p[rows]


def _line(ax, p, *, width=.6, colour=INK, style='-', z=3):
    ax.plot(*p.T, color=colour, linewidth=width, linestyle=style,
            solid_capstyle='round', solid_joinstyle='round', zorder=z)


def _equal(ax):
    ax.set_aspect('equal', adjustable='box')
    ax.autoscale_view()


def _label(ax, point, text, offset, *, leader=False):
    if not isinstance(text, str) or not text.strip() or any(c in text for c in '$?\n'):
        raise ValueError('Supply a short upright label')
    options = dict(arrowstyle='-', color=INK, lw=.55, shrinkB=1.8) if leader else None
    ax.annotate(text, xy=point, xytext=offset, textcoords='offset points',
                ha='left' if offset[0] >= 0 else 'right', va='center', color=INK,
                fontsize=8, fontstyle='normal', fontweight='normal', arrowprops=options, zorder=7)


def _arrow(ax, ends):
    ax.update_datalim(ends)
    ax.annotate('', xy=ends[1], xytext=ends[0], arrowprops=dict(
        arrowstyle='-|>', lw=.75, color=INK, mutation_scale=8, shrinkA=0, shrinkB=0), zorder=5)


def airfoil_outline(ax, profile, *, source):
    """Draw every edge in traversal order. A finite trailing gap stays open."""
    _source(source)
    p, chord = _profile(profile, 2)
    section(ax, p)
    return dict(chord=chord, outline=p)


def airfoil_geometry(ax, profile, *, source, camber=None, thickness=None):
    """Optional mean-line vertices and a measured pair of surface vertex indices."""
    _source(source)
    p, chord = _profile(profile, 2)
    marks = dict(chord=chord, outline=p)
    if camber is not None:
        marks['camber'] = _points(camber, 2, 2)
    if thickness is not None:
        marks['thickness'] = _thickness(p, profile, thickness)
    section(ax, p)
    _line(ax, chord, style='--', width=.55)
    if camber is not None:
        _line(ax, marks['camber'], style='-.', colour=NAVY, width=.75)
    if thickness is not None:
        _line(ax, marks['thickness'], colour=RUST, width=.85, z=5)
    return marks


def airfoil_incidence(ax, profile, *, source, velocity, radius_fraction=.22):
    """Signed angle from the chord to downstream velocity. Return degrees off-art."""
    _source(source)
    p, (le, te) = _profile(profile, 2)
    v = _real(velocity)
    if v.shape != (2,) or not v.any() or not np.isfinite(radius_fraction) or radius_fraction <= 0:
        raise ValueError('Specify a nonzero in-plane flow and positive arc radius fraction')
    c = te - le
    length = np.linalg.norm(c)
    c, v = c / length, v / np.linalg.norm(v)
    alpha = np.arctan2(c[0]*v[1] - c[1]*v[0], c @ v)
    radius = radius_fraction * length
    arrow = np.stack((le - 2*radius*v, le - .15*radius*v))
    section(ax, p)
    _line(ax, np.stack((le - 1.22*radius*c, te)), style='--', width=.55)
    _arrow(ax, arrow)
    if alpha != 0:
        t = np.arctan2(c[1], c[0]) + np.linspace(0., alpha, 49)
        _line(ax, le - radius*np.column_stack((np.cos(t), np.sin(t))))
    _equal(ax)
    return dict(chord=np.stack((le, te)), arrow=arrow, incidence_deg=float(np.degrees(alpha)))


def _project(p, camera):
    if camera is None:
        return p
    if not isinstance(camera, Camera):
        raise ValueError('Supply a wing_geometry.Camera for 3-D coordinates')
    return camera.project(p)[0]


def _network(nodes, edges, camera):
    p = _points(nodes, 2 if camera is None else 3, 2)
    e = _ids(edges, len(p))
    if e.ndim != 2 or e.shape[1] != 2 or np.any(e[:, 0] == e[:, 1]):
        raise ValueError('Supply true connectivity as pairs of distinct vertex IDs')
    xy = _project(p, camera)
    return xy, xy[e]


def _clearance(points, mm_per_unit):
    if mm_per_unit is None:
        return 0.
    scale = _real(mm_per_unit)
    if scale.ndim or scale <= 0:
        raise ValueError('Use a positive finite final scale in mm per geometry unit')
    return points * _MM_PER_PT / float(scale)


def _check_spacing(xy, width_pt, mm_per_unit, name):
    """Check projected centres before encoding controls, sites or selected stations."""
    tolerance = 32*np.finfo(float).eps * np.max(np.abs(xy))
    minimum = max(tolerance, _clearance(width_pt, mm_per_unit))
    points = xy[np.argsort(xy[:, 0])]
    for i, point in enumerate(points):
        start = np.searchsorted(points[:, 0], point[0]-minimum)
        if np.any(np.linalg.norm(points[start:i]-point, axis=1) <= minimum):
            raise ValueError(f'Overlapping {name} in this projection. Change the view or place a detail')


def _controls(ax, xy, edges, primary, moves):
    if primary is None:
        primary = np.ones(len(xy), dtype=bool)
    keep = np.asanyarray(primary)
    if keep.shape != (len(xy),) or keep.dtype.kind != 'b' or np.ma.is_masked(keep):
        raise ValueError('Supply one true/false classification per control')
    if edges is not None:
        ax.plot(*edges.transpose(2, 1, 0), color=INK, linestyle='--', linewidth=.45, zorder=2)
    for ends in moves.values():
        _arrow(ax, ends)
    for mask, symbol, ink in ((keep, 'o', RUST), (~keep, 's', NAVY)):
        if mask.any():
            ax.plot(*xy[mask].T, marker=symbol, markersize=_MARKER_PT, markeredgewidth=_RIM_PT,
                    markerfacecolor='white', color=ink, linestyle='none', zorder=6)
    _equal(ax)


def _moves(xy, moves, camera):
    arrows = {}
    for node, delta in (moves or {}).items():
        index = _ids(node, len(xy))
        vec = _real(delta)
        if index.ndim or vec.shape != (2 if camera is None else 3,):
            raise ValueError('Specify a source node and its displacement vector')
        step = _project(vec, camera)
        if np.linalg.norm(step) <= 1e-12 * np.linalg.norm(vec):
            raise ValueError('The specified motion vanishes in this view')
        arrows[node] = np.stack((xy[index], xy[index]+step))
    return arrows


def airfoil_controls(ax, profile, *, source, nodes, edges=None, primary=None, moves=None,
                     mm_per_unit=None):
    """Control vertices and explicitly connected control polygon over the actual wall."""
    xy, links = (_points(nodes, 2), None) if edges is None else _network(nodes, edges, None)
    _check_spacing(xy, _MARKER_PT + _RIM_PT, mm_per_unit, 'control points')
    arrows = _moves(xy, moves, None)
    marks = airfoil_outline(ax, profile, source=source)
    _controls(ax, xy, links, primary, arrows)
    return dict(marks, controls=xy, edges=links, moves=arrows)


def _wing(source, profiles, camera, center_z, mm_per_unit, *, plan=False):
    _source(source)
    floor = np.sqrt(np.finfo(float).eps)
    if not isinstance(camera, Camera) or (not plan and (
            abs(camera.toward[2]) < floor or np.linalg.norm(camera.toward[:2]) < floor)):
        raise ValueError('Choose a camera resolving both end sections and span')
    profiles = tuple(profiles)
    sections = [_profile(foil, 3) for foil in profiles]
    if len(sections) < 2:
        raise ValueError('Identify both root and tip of the same half-wing')
    rings, chords = zip(*sections)
    physical = np.stack(chords)
    z = physical[:, 0, 2]
    origin = _real(center_z)
    if origin.ndim:
        raise ValueError('Supply one centre-plane z coordinate')
    side = int(np.sign(z[-1] - z[0]))
    span = side * (z - float(origin))
    if span[0] < 0 or np.any(np.diff(span) <= 0):
        raise ValueError('Supply one side in root-to-tip order moving away from the centre plane')
    xy = _project(physical, camera)
    if np.any(np.linalg.norm(xy[:, 1]-xy[:, 0], axis=1) == 0) or np.linalg.matrix_rank(
            xy.reshape(-1, 2)-xy[0, 0]) < 2:
        raise ValueError('Projection hides a chord or collapses the span')
    projected = [_project(p, camera) for p in rings]
    _check_spacing(xy[[0, -1], 0], .95, mm_per_unit, 'root and tip leading edges')
    if not plan:
        for i in (0, -1):
            # Measure perpendicular to the projected chord, excluding foreshortening along it.
            dx, dy = xy[i, 1] - xy[i, 0]
            normal = np.array([-dy, dx]) / np.hypot(dx, dy)
            if np.ptp((projected[i]-xy[i, 0]) @ normal) <= _clearance(_END_PT, mm_per_unit):
                raise ValueError('Projected end thickness disappears under the outline stroke')
    # A sharp station joins the two real lip rails at a single common vertex.
    blunt = np.array([np.ndim(foil.trailing) == 1 for foil in profiles])
    ends = np.stack([p[np.broadcast_to(foil.trailing, (2,))] for p, foil in zip(rings, profiles)])
    trailing = _project(ends, camera).transpose(1, 0, 2)
    if np.array_equal(*trailing):
        trailing = trailing[:1]
    near_tip = side * camera.toward[2] > 0
    return dict(chords=xy, physical_chords=physical, sections=projected, trailing=trailing,
                blunt=blunt, center_z=float(origin), span_sign=side, span_from_center=span,
                near_end=None if plan else ('tip' if near_tip else 'root'))


def _draw_wing(ax, marks, *, plan=False, stations=(), cut=None):
    chords, rings = marks['chords'], marks['sections']
    for rail in (chords[:, 0], *marks['trailing']):
        _line(ax, rail, width=.95)
    for i in sorted({0, len(rings)-1, *stations}):
        end = i in (0, len(rings)-1)
        if not plan:
            _line(ax, rings[i], width=_END_PT if end else .65, colour=RUST if cut == i else INK, z=4)
        if plan or i in stations:
            prominent = end if plan else i == stations[-1 if marks['near_end'] == 'tip' else 0]
            _line(ax, chords[i], width=.85 if prominent else .55,
                  style='-' if plan and end else '--')
    _equal(ax)
    return marks


def wing_oblique(ax, profiles, *, source, camera, center_z=0., mm_per_unit=None):
    """Open wire view of edge rails and real end sections. No surface shading."""
    return _draw_wing(ax, _wing(source, profiles, camera, center_z, mm_per_unit))


def wing_thickness(ax, profiles, *, source, camera, cut, center_z=0., mm_per_unit=None):
    """Emphasize the near physical end section in an oblique view."""
    marks = _wing(source, profiles, camera, center_z, mm_per_unit)
    if cut != marks['near_end']:
        raise ValueError('Choose a camera looking at the specified root or tip cut')
    near = len(marks['sections'])-1 if cut == 'tip' else 0
    return _draw_wing(ax, marks, cut=near)


def _flow(camera, head, velocity, length):
    head, v = _real(head), _real(velocity)
    if head.shape != (3,) or v.shape != (3,) or not v.any() or not np.isfinite(length) or length <= 0:
        raise ValueError('Specify a 3-D head position, nonzero velocity and positive arrow length')
    arrow = _project(np.stack((head-length*v/np.linalg.norm(v), head)), camera)
    if np.linalg.norm(arrow[1]-arrow[0]) < length * 1e-12:
        raise ValueError('Flow collapses along sightline')
    return arrow


def wing_inflow(ax, profiles, *, source, camera, head, velocity, length, center_z=0.,
                mm_per_unit=None):
    marks = _wing(source, profiles, camera, center_z, mm_per_unit)
    marks['arrow'] = _flow(camera, head, velocity, length)
    _arrow(ax, marks['arrow'])
    return _draw_wing(ax, marks)


def wing_planform(ax, profiles, *, source, center_z, head, velocity, length, stations=(),
                  mm_per_unit=None):
    """View from +y with +x right and +z down. Use a documented centre plane."""
    camera = Camera((0, 1, 0), up=(0, 0, -1))
    marks = _wing(source, profiles, camera, center_z, mm_per_unit, plan=True)
    side = marks['span_sign']
    ids = _ids(stations, len(marks['chords'])) if len(stations) else ()
    if np.ndim(ids) != 1:
        raise ValueError('List the station indices to show')
    if len(ids):
        displayed = np.unique([0, *ids, len(marks['chords'])-1])
        _check_spacing(marks['chords'][displayed, 0], .55, mm_per_unit, 'stations')
    root, tip = marks['chords'][[0, -1]]
    dx = .18 * (root[1, 0]-root[0, 0])
    center = np.array([[root[0, 0]-dx, -marks['center_z']], [root[1, 0]+dx, -marks['center_z']]])
    arrow = _flow(camera, head, velocity, length)
    _line(ax, center, style='-.', width=.55)
    _arrow(ax, arrow)
    _label(ax, root[1], 'Root', (4, -4*side))
    _label(ax, tip[1], 'Tip', (4, 0))
    _label(ax, center[0], 'Half-wing', (0, 6*side))
    _label(ax, center[1], 'Centre plane', (4, 6*side))
    return _draw_wing(ax, dict(marks, center=center, arrow=arrow), plan=True, stations=ids)


def wing_twist(ax, profiles, *, source, camera, axis, stations, detail_ax=None, center_z=0.,
               zero_direction=(1., 0.), positive='nose-up', station_labels=None, mm_per_unit=None):
    """Show local chords, explicit zero rays, the actual twist axis and optional section pair."""
    profiles = tuple(profiles)
    marks = _wing(source, profiles, camera, center_z, mm_per_unit)
    chords = marks['physical_chords']
    pivots = _points(axis, 3, len(chords))
    if len(pivots) != len(chords) or not np.array_equal(pivots[:, 2], chords[:, 0, 2]):
        raise ValueError('Register the true pivot at each matching span coordinate')
    ids = _ids(stations, len(chords))
    if ids.ndim != 1 or len(ids) < 2 or np.any(ids[1:] <= ids[:-1]):
        raise ValueError('Identify at least two distinct stations in span order')
    _check_spacing(marks['chords'][ids, 0], .85, mm_per_unit, 'stations')
    labels = {} if station_labels is None else station_labels
    if set(labels) - set(ids):
        raise ValueError('Place station labels on displayed chords only')
    ref = _real(zero_direction)
    if ref.shape == (2,):
        ref = np.broadcast_to(ref, (len(chords), 2))
    if ref.shape != (len(chords), 2) or np.any(ref[:, 0] <= 0):
        raise ValueError('Specify downstream XY zero directions, shared or one per station')
    if positive not in ('nose-up', 'nose-down'):
        raise ValueError('Use the project pitch convention, nose-up or nose-down')
    ref = ref / np.hypot(ref[:, 0], ref[:, 1])[:, None]
    d = chords[:, 1, :2] - chords[:, 0, :2]
    cross = d[:, 0]*ref[:, 1] - d[:, 1]*ref[:, 0]
    pitch = np.degrees(np.arctan2(cross, np.sum(d * ref, axis=1)))
    if positive == 'nose-down':
        pitch = -pitch
    # A short zero-direction guide through the nose. The true pivot is marked separately.
    ray = np.c_[ref, np.zeros(len(chords))] * np.linalg.norm(d, axis=1)[:, None]
    zero = chords[:, :1] + ray[:, None] * np.array([-.18, .45])[None, :, None]
    marks.update(axis=_project(pivots, camera), pitch_deg=pitch, positive=positive,
                 physical_zero=zero, zero=_project(zero, camera), twist_from_root_deg=pitch-pitch[0])
    _draw_wing(ax, marks, stations=ids)
    for i in ids:
        _line(ax, marks['zero'][i], style=':', width=.55, z=2)
        if i in labels:
            name, dx, dy = labels[i]
            _label(ax, marks['chords'][i, 1], name, (dx, dy), leader=True)
    _line(ax, marks['axis'], colour=NAVY, style='-.', width=.75, z=5)
    if detail_ax is not None:
        pair = []
        for i, changed in zip(ids[[0, -1]], (False, True)):
            local = _real(profiles[i].points)[:, :2] - pivots[i, :2]
            pair.append(local)
            section(detail_ax, local, reference=not changed, changed=changed)
            _line(detail_ax, zero[i, :, :2] - pivots[i, :2], style=':', width=.55, z=2)
            _line(detail_ax, chords[i, :, :2] - pivots[i, :2],
                  colour=NAVY if changed else INK, style='--' if changed else '-')
        detail_ax.plot(0, 0, marker='+', markersize=4, color=INK, linestyle='none', zorder=6)
        _equal(detail_ax)
        marks['registered_sections'] = pair
        marks['registered_zero'] = (zero[:, :, :2]-pivots[:, None, :2])[ids[[0, -1]]]
    return marks


def wing_ffd(ax, profiles, *, source, camera, nodes, edges, primary=None, axis=None, moves=None,
             center_z=0., mm_per_unit=None):
    """Project an actual FFD graph in the same camera as its specimen."""
    marks = _wing(source, profiles, camera, center_z, mm_per_unit)
    xy, links = _network(nodes, edges, camera)
    _check_spacing(xy, _MARKER_PT + _RIM_PT, mm_per_unit, 'control points')
    arrows = _moves(xy, moves, camera)
    if axis is not None:
        marks['axis'] = _project(_points(axis, 3, 2), camera)
    _draw_wing(ax, marks)
    if axis is not None:
        _line(ax, marks['axis'], colour=NAVY, style='-.', width=.75, z=5)
    _controls(ax, xy, links, primary, arrows)
    return dict(marks, controls=xy, edges=links, moves=arrows)


def surface_sensors(ax, vertices, *, source, edges, sites, camera=None, active=None, labels=None,
                    mm_per_unit=None):
    """Sites map channel keys to registered vertex rows. Labels map keys to (text, dx, dy) in pt."""
    _source(source)
    xy, links = _network(vertices, edges, camera)
    if not sites or not all(isinstance(k, str) and k.strip() for k in sites):
        raise ValueError('Trace each site to its actual channel key')
    positions = xy[_ids(list(sites.values()), len(xy))]
    if positions.ndim != 2:
        raise ValueError('Use one vertex per physical site')
    _check_spacing(positions, _MARKER_PT + _RIM_PT, mm_per_unit, 'sensor sites')
    labels = {} if labels is None else labels
    active = set(sites) if active is None else set(active)
    if (active | set(labels)) - set(sites):
        raise ValueError('Unknown active or labelled site')
    by_site = dict(zip(sites, positions))
    ax.plot(*links.transpose(2, 1, 0), color=INK, linewidth=.68, zorder=3)
    for key, point in by_site.items():
        used = key in active
        ax.plot(*point, marker='o' if used else 's', markersize=_MARKER_PT, markeredgewidth=_RIM_PT,
                color=RUST if used else NAVY, markerfacecolor=RUST if used else 'white',
                linestyle='none', zorder=6)
    for key, (text, dx, dy) in labels.items():
        _label(ax, by_site[key], text, (dx, dy), leader=True)
    _equal(ax)
    return dict(sites=by_site, edges=links)

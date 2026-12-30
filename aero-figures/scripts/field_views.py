"""Vector mesh and CFD views on caller-owned axes. See references/field-templates.md.

Supply native data, masks, coordinate and unit conventions. No mesher, solver,
vortex extraction, scattered-data interpolation or example flow is included.
"""
from collections import deque
from dataclasses import dataclass
from typing import NamedTuple

import numpy as np
from matplotlib import patheffects
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter

import panel_art as art
from aero_style import INK, RUST
from mesh_edges import mesh_edges
from result_data import field_levels, frame_indices, mesh_lines, vector
from wing_geometry import Camera


_TYPE = dict(color=INK, fontsize=8, fontstyle="normal", fontweight="normal")


def _name(text):
    if not isinstance(text, str) or not text.strip() or any(c in text for c in "\n?？"):
        raise ValueError("Use a short physical name or unit, '1' for dimensionless")
    return text.strip()


def _label(name, unit):
    return f"{_name(name)} ({_name(unit)})"


def _real(a, *, gaps=False):
    v = np.ma.asarray(a)
    if not v.size or v.dtype.kind not in "iuf":
        raise ValueError("Expected real numeric source values")
    if v.dtype.kind in "iu" and (np.any(v > 2**53) or np.any(v < -(2**53))):
        raise ValueError("Rebase large coordinates or clocks together before float conversion")
    v = np.ma.masked_invalid(v.astype(float, copy=False))
    if gaps:
        return v
    if np.ma.is_masked(v):
        raise ValueError("Missing coordinate, limit or sample")
    return v.data


def _axis(a):
    # Check original mixed Python sequences before NumPy can round large integers.
    a = vector(a)
    if a.ndim != 1 or len(a) < 2 or not (np.all(np.diff(a) > 0) or np.all(np.diff(a) < 0)):
        raise ValueError("Supply strictly monotone native coordinates")
    return a


def _extent(x, y):
    return (x.min(), x.max(), y.min(), y.max())


def _window(window, extent):
    bounds = _real(extent if window is None else window)
    if bounds.shape != (4,) or np.any(bounds[::2] >= bounds[1::2]):
        raise ValueError("Use increasing xmin, xmax, ymin, ymax")
    if np.any(bounds[::2] < extent[::2]) or np.any(bounds[1::2] > extent[1::2]):
        raise ValueError("Window outside physical coverage")
    return bounds


def _frame(ax, names, unit, bounds, flow, camera=None):
    if isinstance(names, str) or len(names) != 2:
        raise ValueError("Name both coordinates")
    art.axes(ax, *(_label(s, unit) for s in names))
    ax.set(xlim=bounds[:2], ylim=bounds[2:], aspect="equal")
    if flow is None:
        return
    # The first point is the tail. Both endpoints are in physical coordinates.
    arrow = _real(flow)
    if arrow.shape != (2, 3 if camera is not None else 2):
        raise ValueError("Specify inflow tail and head in the source frame")
    length = np.linalg.norm(arrow[1]-arrow[0])
    if camera is not None:
        arrow, _ = camera.project(arrow)
    if np.linalg.norm(arrow[1]-arrow[0]) <= 1e-10*length or (
            (arrow < bounds[::2]) | (arrow > bounds[1::2])).any():
        raise ValueError("Use a visible nonzero projected flow arrow inside the view")
    ax.annotate("", arrow[1], xytext=arrow[0],
                arrowprops=dict(arrowstyle="-|>", lw=.8, color=INK, shrinkA=0, shrinkB=0))
    ax.annotate("Inflow", arrow[0], xytext=(0, 3), textcoords="offset points", va="bottom",
                bbox=dict(facecolor="white", edgecolor="none", pad=.3), **_TYPE)


def domain_view(ax, patches, *, length_unit, names=("x", "y"), flow=None):
    """Named native polylines. Split disconnected boundaries into separate entries."""
    lines = []
    for role, coordinates in patches:
        points = _real(coordinates)
        if points.ndim != 2 or points.shape[1] != 2 or len(points) < 2:
            raise ValueError("Supply ordered physical patch vertices")
        lines.append((_name(role), points))
    if not lines:
        raise ValueError("Supply the documented boundary patches")
    bounds = _window(None, _extent(*np.concatenate([p for _, p in lines]).T))
    handles = []
    for role, points in lines:
        edges = np.stack((points[:-1], points[1:]), axis=1)
        handles.append(art.section(ax, edges))
        edge = edges[len(edges)//2]
        ax.annotate(role, edge.mean(axis=0), xytext=(3, 3), textcoords="offset points", **_TYPE)
    _frame(ax, names, length_unit, bounds, flow)
    return handles


def _crosses_window(paths, bounds):
    """Require positive visible length, including a segment lying on a window edge."""
    for path in paths:
        start, delta = path[:-1], np.diff(path, axis=0)
        parallel = delta == 0
        low, high = bounds[::2], bounds[1::2]
        outside = np.any(parallel & ((start < low) | (start > high)), axis=1)
        first = np.divide(low-start, delta, where=~parallel, out=np.full_like(delta, -np.inf))
        last = np.divide(high-start, delta, where=~parallel, out=np.full_like(delta, np.inf))
        enter = np.maximum(0., np.minimum(first, last).max(axis=1))
        leave = np.minimum(1., np.maximum(first, last).min(axis=1))
        if np.any(~outside & ~parallel.all(axis=1) & (enter < leave)):
            return True
    return False


def mesh_view(ax, xy, cells=None, *, length_unit, names=("x", "y"), window=None,
              wall=None, stride=(1, 1), boundary_only=False, flow=None):
    """Conforming cyclic polygons or a structured [j, i, xy] grid. Never triangulate."""
    points = _real(xy)
    if points.ndim not in (2, 3) or points.shape[-1] != 2:
        raise ValueError("Expected [node, xy] or [j, i, xy]")
    bounds = _window(window, _extent(points[..., 0], points[..., 1]))
    if points.ndim == 2:
        if cells is None or tuple(stride) != (1, 1):
            raise ValueError("Supply full cell connectivity without display subsampling")
        ids = mesh_edges(points, cells, viewport=bounds)
        inner, outer = points[ids.interior], points[ids.boundary]
    else:
        if cells is not None or len(stride) != 2:
            raise ValueError("Specify only the structured grid and (j, i) display strides")
        j, i = (mesh_lines(n, s) for n, s in zip(points.shape[:2], stride))
        outer = [points[0], points[-1], points[:, 0], points[:, -1]]
        inner = [*points[j[1:-1]], *(points[:, k] for k in i[1:-1])]
    groups = ((() if boundary_only else inner, .22), (outer, .52))
    if not any(_crosses_window(edges, bounds) for edges, _ in groups):
        raise ValueError("No nonzero mesh edge length in the requested window")
    marks = []
    for edges, width in groups:
        if len(edges):
            marks.append(ax.add_collection(LineCollection(edges, colors=INK, linewidths=width,
                                                          clip_on=True)))
    if wall is not None:
        marks.append(art.section(ax, _real(wall)))
    _frame(ax, names, length_unit, bounds, flow)
    return marks


def mesh_detail(parent, detail, xy, cells=None, *, length_unit, window, tag,
                names=("x", "y"), wall=None, flow=None, boundary_only=False):
    """Render the same source twice. Place the detail beside the full domain."""
    if parent is detail:
        raise ValueError("Use distinct overview and detail axes")
    points = _real(xy)
    bounds = _window(window, _extent(points[..., 0], points[..., 1]))
    tag = _name(tag)
    cells = None if cells is None else tuple(tuple(c) for c in cells)
    opts = dict(length_unit=length_unit, names=names, wall=wall)
    mesh_view(parent, points, cells, flow=flow, boundary_only=boundary_only, **opts)
    mesh_view(detail, points, cells, window=bounds, **opts)
    x0, x1, y0, y1 = bounds
    frame = Rectangle((x0, y0), x1-x0, y1-y0, fill=False, ec=INK, lw=.8, ls="--",
                      path_effects=[patheffects.withStroke(linewidth=1.6, foreground="white")],
                      zorder=6)
    parent.add_patch(frame)
    parent.annotate(tag, (x0, y1), xytext=(1, 3), textcoords="offset points",
                    bbox=dict(facecolor="white", edgecolor="none", pad=.3), zorder=7, **_TYPE)
    detail.set_title(tag, **_TYPE)
    return frame


class _Facet(NamedTuple):
    xy: np.ndarray
    depth: float
    slope: np.ndarray
    orientation: float
    fill: str
    edge: str


def _cross(u, v):
    return u[..., 0]*v[..., 1] - u[..., 1]*v[..., 0]


def _facets(xyz, faces, camera, *, iso=False):
    """Orthographic depth is affine over a planar facet. Keep native edge loops."""
    vertices = _real(xyz)
    if vertices.ndim != 2 or vertices.shape[1] != 3 or not isinstance(camera, Camera):
        raise ValueError("Supply spatial vertices and a wing_geometry.Camera")
    xy, depth = camera.project(vertices)
    for face in faces:
        ids = np.asanyarray(face)
        if (ids.ndim != 1 or ids.dtype.kind not in "iu" or np.ma.is_masked(ids)
                or len(ids) < 3 or (iso and len(ids) != 3)
                or ids.min() < 0 or ids.max() >= len(vertices) or len(set(ids)) != len(ids)):
            raise ValueError("Check zero-based cyclic vertex IDs and face type")
        xyz0 = vertices[ids] - vertices[ids[0]]
        normal = np.cross(xyz0[:-1], xyz0[1:]).sum(axis=0)
        area = np.linalg.norm(normal)
        if not area or not np.isfinite(area):
            raise ValueError("Degenerate surface face")
        if np.max(np.abs(xyz0 @ (normal/area))) > 1e-8 * np.max(np.abs(xyz0)):
            raise ValueError("Use solver-supplied planar facets for a warped face")
        toward = normal @ camera.toward
        if abs(toward) <= 1e-12*area:
            continue  # An edge-on face has no visible interior.
        points = xy[ids]
        edges = np.roll(points, -1, axis=0) - points
        turns = np.sign(toward) * _cross(edges, np.roll(edges, -1, axis=0))
        if np.any(turns < -1e-12*abs(toward)):
            raise ValueError("Use convex solver facets or a visibility-resolved export")
        slope = -np.array([normal @ camera.right, normal @ camera.up])/toward
        yield _Facet(points, depth[ids[0]], slope, np.sign(toward),
                     RUST if iso else "white", "none" if iso else INK)


def _depth_order(a, b):
    """Compare depths only over the convex projected overlap, ignoring edge contacts."""
    region = a.xy
    for start, stop in zip(b.xy, np.roll(b.xy, -1, axis=0)):
        gap = b.orientation * _cross(stop-start, region-start)
        if not np.any(gap > 0):
            return 0
        if np.all(gap >= 0):
            continue
        clipped = []
        for k, point in enumerate(region):
            u, v = gap[k-1], gap[k]
            if (u < 0 < v) or (u > 0 > v):
                clipped.append(region[k-1] + (point-region[k-1])*(u/(u-v)))
            if v >= 0:
                clipped.append(point)
        if len(clipped) < 3:
            return 0
        region = np.asarray(clipped)
    delta = region - region[0]
    area2 = abs(_cross(delta[:-1], delta[1:]).sum())
    if area2 <= 1e-12*np.max(np.abs(delta))**2:
        return 0
    za = a.depth + (region-a.xy[0]) @ a.slope
    zb = b.depth + (region-b.xy[0]) @ b.slope
    tol = 128*np.finfo(float).eps*max(np.abs(za).max(), np.abs(zb).max(),
                                     abs(a.depth), abs(b.depth), np.abs(delta).max())
    behind = np.any(za-zb < -tol)
    in_front = np.any(za-zb > tol)
    if behind == in_front:
        raise ValueError("Crossing or coincident facets require a visibility-resolved export")
    return 1 if in_front else -1


def _ordered_faces(parts):
    """Build an occlusion graph. A cycle cannot be drawn by whole-face ordering."""
    lower = np.array([face.xy.min(axis=0) for face in parts])
    upper = np.array([face.xy.max(axis=0) for face in parts])
    after = [[] for _ in parts]
    count = [0]*len(parts)
    active = []
    for i in np.argsort(lower[:, 0], kind="stable"):
        active = [j for j in active if upper[j, 0] > lower[i, 0]]
        for j in active:
            if upper[j, 1] <= lower[i, 1] or upper[i, 1] <= lower[j, 1]:
                continue
            order = _depth_order(parts[i], parts[j])
            if order:
                back, front = (j, i) if order > 0 else (i, j)
                after[back].append(front)
                count[front] += 1
        active.append(i)
    available = deque(i for i, n in enumerate(count) if not n)
    result = []
    while available:
        i = available.popleft()
        result.append(parts[i])
        for j in after[i]:
            count[j] -= 1
            if not count[j]:
                available.append(j)
    if len(result) != len(parts):
        raise ValueError("Cyclic occlusion requires a visibility-resolved solver export")
    return result


def _surface(ax, xyz, faces, camera, length_unit, flow, *, iso=False, body=None):
    parts = list(_facets(xyz, faces, camera, iso=iso))
    if not parts:
        raise ValueError("No visible surface faces")
    if body is not None:
        parts.extend(_facets(*body, camera))
    polygons, _, _, _, fills, strokes = zip(*_ordered_faces(parts))
    visible = np.concatenate(polygons)
    if flow is not None:
        visible = np.vstack((visible, camera.project(_real(flow))[0]))
    bounds = _window(None, _extent(*visible.T))
    collection = PolyCollection(polygons, facecolors=fills, edgecolors=strokes,
                                linewidths=.24, antialiaseds=not iso)
    ax.add_collection(collection)
    _frame(ax, ("Projected u", "Projected v"), length_unit, bounds, flow, camera)
    ax._field_projection = (camera.right.copy(), camera.up.copy(), length_unit)
    return collection


def surface_mesh(ax, xyz, faces, *, camera, length_unit, flow=None):
    """Real surface or exported cut-face mesh, projected at equal scale."""
    return _surface(ax, xyz, faces, camera, length_unit, flow)


def orientation_key(ax, camera, *, origin, length):
    """A projected positive-axis triad, located in the same world frame as the object."""
    segments = camera.axes(origin=origin, length=length)
    for label, (start, end) in zip(("x", "y", "z"), segments):
        if np.linalg.norm(end-start) < 1e-10*length:
            continue
        ax.annotate("", end, xytext=start, arrowprops=dict(arrowstyle="-|>", lw=.6,
                                                          color=INK, shrinkA=0, shrinkB=0))
        ax.annotate(label, end, xytext=(1, 1), textcoords="offset points", **_TYPE)
    return segments


def iso_view(ax, xyz, faces, *, camera, criterion, threshold, criterion_unit,
             length_unit, body=None, flow=None):
    """Solver-extracted triangular isosurface, coloured by membership only."""
    level, xyz = _real(threshold), _real(xyz)
    faces = tuple(faces)
    if any(np.ma.is_masked(face) for face in faces):
        raise ValueError("Use complete solver triangle indices")
    faces = np.asanyarray(faces)
    if (level.ndim or xyz.ndim != 2 or xyz.shape[1] != 3 or faces.ndim != 2
            or faces.shape[1] != 3 or not len(faces) or faces.dtype.kind not in "iu"
            or np.ma.is_masked(faces) or faces.min() < 0 or faces.max() >= len(xyz)):
        raise ValueError("Supply a scalar level, 3-D vertices and triangles referencing them")
    used = xyz[np.unique(faces)]
    if np.linalg.matrix_rank(used-used[0]) < 3:
        raise ValueError("Referenced isosurface vertices are planar")
    label = _label(f"{_name(criterion)} = {float(level)}", criterion_unit)
    artist = _surface(ax, xyz, faces, camera, length_unit, flow, iso=True, body=body)
    ax.set_title(label, **_TYPE)
    return artist


class Record(NamedTuple):
    """Source locator, common physical frame, run and calibrated clock identifiers."""
    source: str
    frame: str
    run: str
    clock: str


def _record(record):
    if not isinstance(record, Record):
        raise ValueError("Supply a Record identifying the source, physical frame, run and clock")
    for value in record:
        _name(value)
    return record


def _support(values):
    ok = ~np.ma.getmaskarray(values)
    return ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]


@dataclass(frozen=True)
class Plane:
    """Rectilinear nodal field indexed [y, x]. True marks solid. Missing samples stay missing."""
    x: object
    y: object
    values: object
    quantity: str
    unit: str
    length_unit: str
    names: tuple = ("x", "y")
    solid: object = None
    walls: tuple = ()
    station: tuple = None
    record: Record = None
    support: str = "plane"

    def __post_init__(self):
        x, y = _axis(self.x), _axis(self.y)
        z = _real(self.values, gaps=True)
        if z.shape != (y.size, x.size):
            raise ValueError("Expected native values[y, x]")
        _label(self.quantity, self.unit)
        key = self.quantity.casefold().replace("_", "").replace(" ", "")
        if self.support != "plane" or any(s in key for s in
                ("surfacepressure", "wallpressure", "surfacecp", "wallcp", "表面压力", "壁面压力")):
            raise ValueError("For surface pressure use a visibility-resolved solver surface export")
        if self.record is not None:
            _record(self.record)
        if self.station is not None:
            normal, position = self.station
            value = _real(position)
            if _name(normal) in self.names or value.ndim:
                raise ValueError("Specify the oriented out-of-plane normal and physical coordinate")
            object.__setattr__(self, "station", (normal, float(value)))
        if isinstance(self.names, str) or len(self.names) != 2 or self.names[0] == self.names[1]:
            raise ValueError("Supply two distinct coordinate names")
        for name in self.names:
            _label(name, self.length_unit)
        solid = np.zeros(z.shape, dtype=bool) if self.solid is None else np.asanyarray(self.solid)
        if solid.dtype.kind != "b" or np.ma.is_masked(solid) or solid.shape != z.shape:
            raise ValueError("Use the native boolean solid mask")
        walls = tuple(_real(ring) for ring in self.walls)
        for ring in walls:
            if (ring.ndim != 2 or ring.shape[1] != 2 or len(ring) < 4
                    or not np.array_equal(ring[0], ring[-1]) or not solid.any()):
                raise ValueError("Supply explicitly closed wall rings and their native solid mask")
        z = np.ma.masked_where(solid, z)
        if not _support(z).any():
            raise ValueError("No fully supported native quadrilateral for contours")
        for key, value in (("x", x), ("y", y), ("values", z), ("solid", solid),
                           ("walls", walls), ("names", tuple(self.names))):
            object.__setattr__(self, key, value)


class Scale(NamedTuple):
    quantity: str
    unit: str
    levels: np.ndarray
    centre: object
    norm: object
    cmap: object


def shared_scale(planes, *, limits, intervals=12, centre=None):
    """One calibrated range per quantity. Pass a centre for signed comparisons."""
    planes = tuple(planes)
    if not planes or len({(p.quantity, p.unit) for p in planes}) != 1:
        raise ValueError("Group planes by one quantity and unit")
    levels = field_levels([p.values for p in planes], limits, intervals, centre=centre)
    style = art.field_scale(*levels[[0, -1]], mode="signed" if centre is not None else "magnitude",
                            centre=centre)
    if centre is not None:
        # Keep the dark blue and red branches distinct even in the bins beside zero.
        negative = LinearSegmentedColormap.from_list("below", ["#113B79", "#030A1D"])
        positive = LinearSegmentedColormap.from_list("above", ["#941C14", "#BC470D"])
        t = np.linspace(0., 1., 128)
        style["cmap"] = ListedColormap(np.vstack((negative(t), positive(t))), "signed_dark")
    return Scale(planes[0].quantity, planes[0].unit, levels, centre, **style)


def _ticks(scale):
    n = len(scale.levels) - 1
    return scale.levels[np.unique(np.rint(np.linspace(0, n, min(5, n+1))).astype(int))]


def _level_format(scale):
    """Keep the exponent in each value and resolve closely spaced levels."""
    gap = np.diff(scale.levels).min()
    if gap <= 0:
        raise ValueError("Rescale indistinguishable field boundaries before display")
    for digits in range(6, 18):
        shown = np.array([float(format(v, f".{digits}g")) for v in scale.levels])
        if np.all(np.abs(shown-scale.levels) <= gap/1000):
            break
    return FuncFormatter(lambda value, pos=None: format(float(value), f".{digits}g"))


def field_key(cax, scale, *, orientation="horizontal"):
    """Use a dedicated axis. The discrete bins match the vector filled contours."""
    from matplotlib.cm import ScalarMappable
    mappable = ScalarMappable(norm=scale.norm, cmap=scale.cmap)
    key = cax.figure.colorbar(mappable, cax=cax, orientation=orientation, ticks=_ticks(scale),
                              boundaries=scale.levels, spacing="uniform", format=_level_format(scale))
    key.set_label(_label(scale.quantity, scale.unit), **_TYPE)
    key.ax.tick_params(labelsize=8, colors=INK)
    key.solids.set_rasterized(False)
    return key


def _visible_support(p, bounds):
    def overlaps(axis, lo, hi):
        return ((np.minimum(axis[:-1], axis[1:]) < hi) &
                (np.maximum(axis[:-1], axis[1:]) > lo))

    cells = _support(p.values)
    cells &= overlaps(p.x, *bounds[:2])[None, :] & overlaps(p.y, *bounds[2:])[:, None]
    if not cells.any():
        raise ValueError("No supported quadrilateral intersects the field window")
    return cells


def _sign_cues(ax, p, bounds, cells, labelled):
    """Identify real samples when even the nearest signed isolines fall outside the data."""
    nodes = np.zeros(p.values.shape, dtype=bool)
    for u in (0, 1):
        for v in (0, 1):
            nodes[u:u+cells.shape[0], v:v+cells.shape[1]] |= cells
    nodes &= ((bounds[0] <= p.x) & (p.x <= bounds[1]))[None, :]
    nodes &= ((bounds[2] <= p.y) & (p.y <= bounds[3]))[:, None]
    for sign, text in ((-1, "−"), (1, "+")):
        if sign in labelled:
            continue
        values = np.where(nodes, p.values.data*sign, -np.inf)
        j, i = np.unravel_index(values.argmax(), values.shape)
        if values[j, i] > 0:
            ax.annotate(text, (p.x[i], p.y[j]), ha="center", va="center", zorder=6,
                        bbox=dict(facecolor="white", edgecolor="none", pad=.2), **_TYPE)


def field_view(ax, plane, scale, *, window=None, flow=None, label_levels=True):
    """Physical pressure, speed or signed component. No inferred streamlines."""
    p = plane
    if not isinstance(p, Plane) or p.support != "plane":
        raise ValueError("Use a rectilinear Plane. Surface values require a solver export")
    if (p.quantity, p.unit) != (scale.quantity, scale.unit):
        raise ValueError("Mismatched quantity or unit on field key")
    if p.values.min() < scale.levels[0] or p.values.max() > scale.levels[-1]:
        raise ValueError("Unreported saturation. Rebuild the common scale")
    bounds = _window(window, _extent(p.x, p.y))
    supported = _visible_support(p, bounds)
    fmt = _level_format(scale)
    labelled = set()
    image = ax.contourf(p.x, p.y, p.values, levels=scale.levels, cmap=scale.cmap,
                        norm=scale.norm, corner_mask=False, antialiased=False)
    lines = [v for v in _ticks(scale)[1:-1] if p.values.min() < v < p.values.max()]
    if lines:
        styles = ["--" if scale.centre is not None and v < scale.centre else "-" for v in lines]
        contours = ax.contour(p.x, p.y, p.values, levels=lines, colors=INK, linewidths=.38,
                              corner_mask=False, linestyles=styles)
        contours.set_path_effects([patheffects.withStroke(linewidth=.95, foreground="white")])
        if label_levels:
            signs = {fmt(v): np.sign(v) for v in lines}
            for text in ax.clabel(contours, colors=INK, fontsize=8, inline=False, fmt=fmt):
                text.set_rotation(0)
                text.set_fontstyle("normal")
                text.set_bbox(dict(facecolor="white", edgecolor="none", pad=.2))
                # A candidate level can be absent, unlabelled or outside this crop.
                xy = text.get_position()
                if isinstance(xy, (tuple, list, np.ndarray)) and len(xy) == 2:
                    if not (bounds[0] <= xy[0] <= bounds[1] and bounds[2] <= xy[1] <= bounds[3]):
                        text.set_visible(False)
                    elif text.get_visible() and text.get_text() in signs:
                        labelled.add(signs[text.get_text()])
    if p.solid.any() and not p.walls:
        ax.contour(p.x, p.y, p.solid.astype(float), levels=[.5], colors=INK, linewidths=.72)
    for ring in p.walls:
        ax.fill(*ring.T, facecolor="white", edgecolor=INK, linewidth=.75, zorder=4)
    if scale.centre == 0 and not {-1, 1}.issubset(labelled):
        _sign_cues(ax, p, bounds, supported, labelled)
    _frame(ax, p.names, p.length_unit, bounds, flow)
    return image


class Cut(NamedTuple):
    plane: Plane
    outline: np.ndarray
    station: str


def native_slice(x, y, z, volume, *, normal, index, quantity, unit, length_unit,
                 solid=None, walls=(), record=None):
    """Extract one native [z, y, x] station and the corresponding world-space outline."""
    xyz = tuple(map(_axis, (x, y, z)))
    if normal not in ("x", "y", "z"):
        raise ValueError("Name a native cut normal")
    d = "xyz".index(normal)
    if (isinstance(index, bool) or not isinstance(index, (int, np.integer))
            or not 0 <= index < len(xyz[d])):
        raise ValueError("Choose a valid nonnegative native station index")
    selection = [slice(None)]*3
    selection[2-d] = index

    def extract(values):
        a = np.asanyarray(values)
        if a.shape != tuple(len(c) for c in xyz[::-1]):
            raise ValueError("Expected a volume indexed [z, y, x]")
        return a[tuple(selection)]

    u, v = [k for k in range(3) if k != d]
    names = ("xyz"[u], "xyz"[v])
    plane = Plane(xyz[u], xyz[v], extract(volume), quantity, unit, length_unit,
                  names, None if solid is None else extract(solid), walls,
                  station=(normal, xyz[d][index]), record=record)
    outline = np.empty((5, 3))
    outline[:, d] = xyz[d][index]
    outline[:, u] = xyz[u][[0, -1, -1, 0, 0]]
    outline[:, v] = xyz[v][[0, 0, -1, -1, 0]]
    return Cut(plane, outline, _label(f"{normal} = {xyz[d][index]}", length_unit))


def field_slice(spatial_ax, section_ax, cut, scale, *, camera, flow=None, probes=None):
    """Mark a native cut on an existing spatial view and render its true plane."""
    registered = vars(spatial_ax).get("_field_projection")
    if registered is not None:
        right, up, unit = registered
        if (unit != cut.plane.length_unit or not np.array_equal(right, camera.right)
                or not np.array_equal(up, camera.up)):
            raise ValueError("Use the spatial view's camera and length unit")
    outline, _ = camera.project(cut.outline)
    if np.linalg.matrix_rank(outline - outline[0]) < 2:
        raise ValueError("The selected camera collapses the cut")
    if probes is not None:
        sites = _real(probes)
        if (sites.ndim != 2 or sites.shape[1] != 3 or
                np.any(sites < cut.outline.min(axis=0)) or np.any(sites > cut.outline.max(axis=0))):
            raise ValueError("Supply registered 3-D probe sites on this exact native cut")
    image = field_view(section_ax, cut.plane, scale, flow=flow)
    # The native cut can extend beyond the isosurface. Keep its real corners visible.
    for axis, values in zip(("x", "y"), outline.T):
        lo, hi = getattr(spatial_ax, f"get_{axis}lim")()
        getattr(spatial_ax, f"set_{axis}lim")(min(lo, values.min()), max(hi, values.max()))
    spatial_ax.plot(*outline.T, color=INK, ls="--", lw=.75, zorder=5,
                    path_effects=[patheffects.withStroke(linewidth=1.5, foreground="white")])
    spatial_ax.annotate(cut.station, outline[0], xytext=(2, 3), textcoords="offset points",
                        bbox=dict(facecolor="white", edgecolor="none", pad=.3), **_TYPE)
    if probes is not None:
        uv = ["xyz".index(s) for s in cut.plane.names]
        for ax, xy in ((spatial_ax, camera.project(sites)[0]), (section_ax, sites[:, uv])):
            ax.plot(*xy.T, "o", mec=INK, mfc="white", ms=3, mew=.7, zorder=6)
    section_ax.set_title(cut.station, **_TYPE)
    return image


def _registered(planes):
    if not planes:
        raise ValueError("Supply registered planes")
    ref = planes[0]
    for p in planes[1:]:
        if ((p.names, p.length_unit, p.quantity, p.unit, p.station) !=
                (ref.names, ref.length_unit, ref.quantity, ref.unit, ref.station)
                or (p.record and p.record.frame) != (ref.record and ref.record.frame)
                or not np.array_equal(p.x, ref.x) or not np.array_equal(p.y, ref.y)):
            raise ValueError("Use the same coordinate frame, cut station, native axes, quantity and units")


def field_curve(map_axes, curve_ax, planes, scale, *, time, response, time_unit,
                signal, signal_unit, labels=None, spectrum=None, flow=None,
                frame_times=None, event_rows=None, tolerance=None, signal_record=None):
    """One run. Pair labelled spatial views or match observed events to native frames."""
    planes, map_axes = tuple(planes), tuple(map_axes)
    t, y = _axis(time), _real(response, gaps=True)
    if not planes or not map_axes or np.any(np.diff(t) <= 0) or y.shape != t.shape or not y.count():
        raise ValueError("Supply a time-ordered signal and its corresponding planes")
    if labels is not None:
        labels = tuple(map(_name, labels))
        if (any(v is not None for v in (frame_times, event_rows, tolerance))
                or len(labels) != len(planes) or len(labels) != len(map_axes)
                or len(set(labels)) != len(labels)
                or any(p.length_unit != planes[0].length_unit for p in planes)):
            raise ValueError("Separate labelled case views from timed events")
        for names in {p.names for p in planes}:
            _registered([p for p in planes if p.names == names])
        if any(p.record is not None for p in planes) or signal_record is not None:
            recorded = [_record(p.record) for p in planes]
            if signal_record is not None:
                recorded.append(_record(signal_record))
            if len({(r.run, r.frame) for r in recorded}) > 1:
                raise ValueError("Use views from the same run and physical frame")
    else:
        _registered(planes)
        signal_id = _record(signal_record)
        for p in planes:
            source = _record(p.record)
            if (source.run, source.clock, source.frame) != (signal_id.run, signal_id.clock, signal_id.frame):
                raise ValueError("Event fields and signal must share a run, calibrated clock and physical frame")
        frames, rows = vector(frame_times), np.asanyarray(event_rows)
        if (frames.shape != (len(planes),) or tolerance is None or rows.ndim != 1
                or rows.dtype.kind not in "iu" or np.ma.is_masked(rows)
                or len(map_axes) != len(rows) or np.any(rows < 0)
                or np.any(rows >= len(t)) or np.ma.is_masked(y[rows])):
            raise ValueError("Check frame times, tolerance and observed event rows")
        indices, dt = frame_indices(frames, t[rows], tolerance)
    art.axes(curve_ax, _label("Time", time_unit), _label(signal, signal_unit))
    art.trace(curve_ax, t, y, role="response", label=signal)
    if spectrum is not None:
        ax, frequency, value, frequency_unit, name, unit = spectrum
        f, v = _axis(frequency), _real(value, gaps=True)
        if np.any(np.diff(f) <= 0) or f.shape != v.shape or not v.count():
            raise ValueError("Supply an ordered, precomputed spectrum")
        art.axes(ax, _label("Frequency", frequency_unit), _label(name, unit))
        art.trace(ax, f, v, role="response", label=name)
    if labels is not None:
        for ax, p, title in zip(map_axes, planes, labels):
            field_view(ax, p, scale, flow=flow)
            ax.set_title(title, **_TYPE)
        return None
    for event, (ax, row, idx) in enumerate(zip(map_axes, rows, indices), 1):
        field_view(ax, planes[idx], scale, flow=flow)
        ax.set_title(_label(f"({event}) t = {frames[idx]}", time_unit), **_TYPE)
        curve_ax.plot(t[row], y[row], "o", mec=INK, mfc="white", ms=4, zorder=4)
        curve_ax.annotate(f"({event})", (t[row], y[row]), xytext=(3, 3),
                          textcoords="offset points", **_TYPE)
    return indices, dt


def field_matrix(axes, planes, scale, *, rows, columns, flow=None):
    """Aligned conditions or instants, one common quantity, one supplied time/order key."""
    rows, columns = tuple(map(_name, rows)), tuple(map(_name, columns))
    axes, planes = [tuple(map(tuple, grid)) for grid in (axes, planes)]
    if (not rows or not columns or len(set(rows)) != len(rows) or len(set(columns)) != len(columns)
            or any(len(g) != len(rows) or any(len(line) != len(columns) for line in g)
                   for g in (axes, planes))):
        raise ValueError("Use a rectangular array and distinct row and column keys")
    present = [p for row in planes for p in row if p is not None]
    _registered(present)
    images = []
    for i, group in enumerate(planes):
        for j, p in enumerate(group):
            ax = axes[i][j]
            if p is None:
                p = present[0]
                _frame(ax, p.names, p.length_unit, _extent(p.x, p.y), None)
                ax.text(.5, .5, "No sample", transform=ax.transAxes, ha="center", **_TYPE)
                images.append(None)
            else:
                images.append(field_view(ax, p, scale, flow=flow))
            if i == 0:
                ax.set_title(columns[j], **_TYPE)
            if j == 0:
                ax.set_ylabel(rows[i] + "\n" + _label(p.names[1], p.length_unit), **_TYPE)
            else:
                ax.set_ylabel("")
                ax.tick_params(labelleft=False)
            if i < len(rows)-1:
                ax.set_xlabel("")
                ax.tick_params(labelbottom=False)
    return images

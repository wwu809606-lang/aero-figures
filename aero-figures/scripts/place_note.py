"""Place a movable note in an explicit free region. Use after final axes layout."""
from matplotlib.transforms import Bbox
from math import isfinite


def place_note(ax, label, candidates, *, avoid, clearance_pt=2, **style):
    """Try ordered axes-fraction positions for a Text, avoiding artists or display boxes.

    Supply all obstacles. Line2D uses its bounding box, deliberately conservative.
    Move the note only. Never move a measurement, arrow target or event marker.
    """
    if not isfinite(clearance_pt) or clearance_pt<0 or not str(label).strip():
        raise ValueError('Check the note and clearance')
    fig=ax.figure
    fig.canvas.draw()
    render=fig.canvas.get_renderer()
    gap=render.points_to_pixels(clearance_pt)
    border=ax.get_window_extent(render)
    limits=[]
    for item in avoid:
        if hasattr(item,'get_visible') and not item.get_visible():continue
        rect=item.get_window_extent(render) if hasattr(item,'get_window_extent') else item
        if not all(isfinite(x) for x in rect.extents):
            raise ValueError('Supply a finite display box, including marker sizes when needed')
        limits.append(Bbox.from_extents(*rect.extents).padded(gap))
    artist=ax.text(0,0,label,transform=ax.transAxes,**style)
    try:
        for x,y in candidates:
            if not all(isfinite(v) and 0<=v<=1 for v in (x,y)):
                raise ValueError('Use axes coordinates between zero and one')
            artist.set_position((x,y))
            box=artist.get_window_extent(render)
            if (border.contains(box.x0-gap,box.y0-gap) and border.contains(box.x1+gap,box.y1+gap)
                    and not any(box.overlaps(v) for v in limits)):
                return artist
        raise ValueError('No clear position. Move the key outside the axes or reflow the panel.')
    except Exception:
        artist.remove()
        raise

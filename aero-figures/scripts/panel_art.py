"""Native Matplotlib marks for sourced sections, measured traces and physical fields.
Never generate samples. Set units, legends, provenance and layout at the call site.
"""
import numpy as np
from matplotlib import colors
from matplotlib.collections import LineCollection
from aero_style import INK, NAVY, RUST, OCHRE, series_colours

def _complete_real(values):
    """Validate physical coordinates or scale limits before discarding any mask."""
    def check_nested(items):
        for part in items:
            if isinstance(part, (list, tuple)):
                check_nested(part)
            elif np.ma.is_masked(part) or (isinstance(part, (int, np.integer)) and abs(int(part)) > 2**53):
                raise ValueError('Resolve masked coordinates or rebase large integers')
    if isinstance(values, (list, tuple)):
        check_nested(values)
    raw = np.ma.asarray(values)
    if (np.ma.is_masked(raw) or raw.dtype.kind not in 'iuf' or not raw.size
            or not np.isfinite(raw.data).all()):
        raise ValueError('Supply complete finite real values. For gaps, pass only observed edges')
    if ((raw.dtype.kind in 'iu' and np.any((raw.data > 2**53) | (raw.data < -(2**53))))
            or (raw.dtype.kind == 'f' and raw.itemsize > 8)):
        raise ValueError('Rebase or rescale coordinates before float64 conversion')
    return raw.data.astype(float, copy=False)

def section(ax, xy, *, reference=False, changed=False):
    """Supply a complete ordered contour or explicit face segments for disconnected pieces."""
    pts = _complete_real(xy)
    if reference and changed:
        raise ValueError('Choose one role for a section')
    if pts.ndim==2 and pts.shape[1]==2 and len(pts)>=3:
        segments = np.stack([pts[:-1],pts[1:]],axis=1)
    elif pts.ndim==3 and pts.shape[1:]==(2,2):
        segments = pts
    else:
        raise ValueError('Expected N x 2 coordinates or N x 2 x 2 edges')
    line = LineCollection(segments,colors=NAVY if changed else ('#000000' if reference else INK),
                          linewidths=.70 if reference else .89,capstyle='round',zorder=4)
    ax.add_collection(line)
    ax.autoscale_view()
    ax.set_aspect('equal', adjustable='box')
    return line

def axes(ax, xlabel, ylabel):
    """Compact axes. Choose data limits and meaningful tick positions explicitly."""
    ax.set_xlabel(xlabel,fontsize=9.3,color=INK)
    ax.set_ylabel(ylabel,fontsize=9.3,color=INK)
    ax.tick_params(direction='in',length=3,width=.6,labelsize=8,colors=INK)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_color(INK)
        s.set_linewidth(.65)
    return ax

def trace(ax, x, y, *, role, label, count=1, index=0, experiment=False, **kwargs):
    """One supported trace in supplied order. Masked samples and NaNs break lines."""
    if role not in ('measurement','computed','command','fit','response'):
        raise ValueError('Specify what was observed or prescribed')
    if not 0<=index<count or not isinstance(label,str) or not label.strip():
        raise ValueError('Identify the series and its role')
    samples=[]
    for values in (x,y):
        a=np.ma.asarray(values)
        if a.ndim!=1 or a.dtype.kind not in "iuf" or (a.dtype.kind=="f" and a.itemsize>8):
            raise ValueError('Supply one-dimensional real numeric samples')
        if ((a.dtype.kind in "iu" and np.any((a>2**53)|(a<-(2**53)))) or
                (isinstance(values,(list,tuple)) and a.dtype.kind=="f" and
                 any(isinstance(k,(int,np.integer)) and abs(int(k))>2**53 for k in values))):
            raise ValueError('Rebase integer coordinates before float64 conversion')
        samples.append(a.astype(float).filled(np.nan))
    u,v=samples
    if (u.shape!=v.shape or np.isinf(u).any() or np.isinf(v).any()
            or not (np.isfinite(u)&np.isfinite(v)).any()):
        raise ValueError('Need aligned real samples')
    colour=series_colours(count)[index]
    if experiment and count==2:
        colour=OCHRE if role=='measurement' else INK
    style=dict(color=colour,linewidth=1.1,linestyle=('-','--','-.',':',(0,(5,2,1,2,1,2)))[index],label=label)
    if role=='measurement':
        style.update(linestyle='none',marker=('o','s','^','D','v')[index],markersize=3.5,
                     markerfacecolor='white',markeredgewidth=.85)
    elif experiment and count==2:style.update(linestyle='-')
    style.update(kwargs)
    good=np.isfinite(u)&np.isfinite(v)
    single=np.flatnonzero(good & ~np.r_[False,good[:-1]] & ~np.r_[good[1:],False])
    if single.size:
        if style.get('marker') in (None,'',' ','None','none'):
            style.update(marker=('o','s','^','D','v')[index],markevery=single.tolist())
            if 'ms' not in style:style.setdefault('markersize',3.6)
        elif style.get('markevery') is not None:
            every=style['markevery']
            if isinstance(every,(int,np.integer)) and every>0:
                every=np.arange(0,len(u),every)
            elif isinstance(every,(list,np.ndarray,slice)):
                every=np.arange(len(u))[every]
            else:
                raise ValueError('Use explicit marker indices to retain isolated samples')
            style['markevery']=np.union1d(single,every).tolist()
        if single.size==good.sum():style['linestyle']='none'
    line,=ax.plot(u,v,**style)
    return line

def field_scale(lo,hi,*,mode,centre=0.):
    """Return a shared scale to reuse across matched panels, with saturation visible on the key."""
    limits = _complete_real([lo, hi, centre] if mode == 'signed' else [lo, hi])
    if limits.ndim != 1 or not limits[0] < limits[1]:
        raise ValueError('Supply finite calibrated limits')
    lo, hi = limits[:2]
    if mode=='signed':
        centre = limits[2]
        if not lo<centre<hi:raise ValueError('Diverging fields need a meaningful interior reference')
        return dict(norm=colors.TwoSlopeNorm(centre,vmin=lo,vmax=hi),cmap=colors.LinearSegmentedColormap.from_list('signed_ink',['#125CB3','#113B79','#15131A','#751C19','#B62D1E']))
    if mode not in ('magnitude','phase'):
        raise ValueError('Choose a physical quantity and scale')
    return dict(norm=colors.Normalize(lo,hi,clip=False),cmap=colors.LinearSegmentedColormap.from_list('phase_ink',['#113B79','#005B56','#843408','#A32319','#632276','#113B79']) if mode=='phase' else colors.LinearSegmentedColormap.from_list('sequential_ink',['#090D18','#12356A','#056F80']))

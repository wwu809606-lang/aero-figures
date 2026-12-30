"""Small experimental plot utilities. Import from a staged job or run with a job path."""
import json,sys,csv
from pathlib import Path
import numpy as np
from matplotlib.colors import Normalize,TwoSlopeNorm,to_rgba,is_color_like

def _series(values):
    v = np.ma.asarray(values)
    if v.ndim == 1 and v.dtype.kind in 'OUS':
        # Retain the CSV reader path and its existing missing-value convention.
        parsed = []
        for item in v:
            if item is None or np.ma.is_masked(item):
                parsed.append(np.nan)
                continue
            if isinstance(item, str) and item.strip().lstrip('+-').isdigit():
                item = int(item)
            if isinstance(item, (int, np.integer)) and abs(int(item)) > 2**53:
                raise ValueError('Rebase large integer values before float64 conversion')
            parsed.append(float(item))
        v = np.asarray(parsed, dtype=float)
        return v
    if v.ndim != 1 or v.dtype.kind not in 'iuf' or (v.dtype.kind == 'f' and v.itemsize > 8):
        raise ValueError('Use real numeric vectors and explicit masks or NaN')
    if ((v.dtype.kind in 'iu' and np.any((v > 2**53) | (v < -(2**53)))) or
            (isinstance(values, (list, tuple)) and v.dtype.kind == 'f' and
             any(isinstance(x, (int, np.integer)) and abs(int(x)) > 2**53 for x in values))):
        raise ValueError('Rebase large integer values before float64 conversion')
    return v.astype(float).filled(np.nan)

def aligned(x,*ys):
    arrays=[_series(a) for a in (x,*ys)]
    if not ys or any(a.size!=arrays[0].size for a in arrays) or not arrays[0].size:raise ValueError('Use equal nonempty vectors')
    if any(np.isinf(a).any() for a in arrays):raise ValueError('Infinite observation')
    if not (np.isfinite(arrays[0]) & np.isfinite(arrays[1])).any():raise ValueError('No visible observation')
    return arrays

def measurement(ax,x,y,label,colour='#000000',marker='o'):
    x,y=aligned(x,y)
    return ax.plot(x,y,linestyle='none',color=colour,marker=marker,mfc='white',mec=colour,ms=3.8,mew=.85,label=label,zorder=4)[0]

def _isolated(good):
    return good & ~np.r_[False,good[:-1]] & ~np.r_[good[1:],False]

def trace(ax,x,y,label,colour='#000000',dash='-',*,marker='o'):
    x,y=aligned(x,y)
    good=np.isfinite(x)&np.isfinite(y)
    if dash in (None,'',' ','None','none'):raise ValueError('A trace needs a visible stroke')
    isolated=np.flatnonzero(_isolated(good))
    style={}
    if isolated.size:
        if marker in (None,'',' ','None','none'):raise ValueError('Retain isolated samples with markers')
        style.update(marker=marker,markevery=isolated.tolist(),markersize=3.6)
        if isolated.size==good.sum():dash='none'
    return ax.plot(x,y,color=colour,ls=dash,lw=1.1,label=label,zorder=3,**style)[0]

def interval(ax,x,lower,upper,label,colour='#000000'):
    x,lower,upper=aligned(x,lower,upper)
    if not isinstance(label,str) or not label.strip() or np.any(lower>upper):raise ValueError('Define the interval and check the bounds')
    if not np.isfinite(x).all() or not (np.all(x[1:]>x[:-1]) or np.all(x[1:]<x[:-1])):raise ValueError('Split each ordered branch before outlining an interval')
    use=np.isfinite(lower)
    if not np.array_equal(use,np.isfinite(upper)):
        raise ValueError('An interval needs both endpoints or two explicit missing values')
    single=_isolated(use)
    runs=use & ~single
    artist=None
    if runs.any():
        artist=ax.fill_between(x,lower,upper,where=runs,facecolor='none',edgecolor=colour,
                               linewidth=.7,alpha=1,label=label,zorder=1)
    if single.any():
        bars=ax.vlines(x[single],lower[single],upper[single],colors=colour,linewidth=.8,
                       label='_nolegend_' if runs.any() else label,zorder=2)
        for edge in (lower,upper):
            ax.plot(x[single],edge[single],color=colour,linestyle='none',marker='_',
                    markersize=5,markeredgewidth=.8,zorder=2)
        if not runs.any():artist=bars
    return artist

def paired(before,after):
    """Input sequences contain one (independent ID, estimate) per unit. Never silently discard a pair."""
    def records(pairs):
        out={}
        for k,y in pairs:
            if np.ma.is_masked(k) or not isinstance(k,(str,int,float,np.integer,np.floating)) or isinstance(k,bool):raise ValueError('Use a nonempty text or finite numeric ID')
            if isinstance(k,str):
                k=k.strip()
                if not k or k.casefold() in {'nan','n/a','null','none','<na>'}:raise ValueError('Missing ID')
            elif not np.isfinite(k):raise ValueError('Nonfinite ID')
            if k in out or y is None or np.ma.is_masked(y):raise ValueError('Missing or repeated pair data')
            value=float(_series([y])[0])
            if not np.isfinite(value):raise ValueError('Missing or repeated pair data')
            out[k]=value
        return out
    a,b=records(before),records(after)
    if not a or a.keys()!=b.keys():raise ValueError('Resolve missing or unmatched observations explicitly')
    return [(k,a[k],b[k],b[k]-a[k]) for k in a]

def shared_scale(planes,centre=None):
    """Keep original masks for plotting. Combine only the physical finite support."""
    ext=[]
    for field in planes:
        a=np.ma.masked_invalid(np.ma.asarray(field,dtype=float))
        if not a.count():raise ValueError('Plane has no valid cells')
        ext.extend([float(a.min()),float(a.max())])
    if not ext or min(ext)==max(ext):raise ValueError('Define a physical range for empty or constant data')
    if centre is None:return Normalize(min(ext),max(ext))
    if not np.isfinite(centre):raise ValueError('Physical centre must be finite')
    d=max(abs(t-centre) for t in ext)
    return TwoSlopeNorm(vmin=centre-d,vcenter=centre,vmax=centre+d)

def verify(job):
    p=Path(job).resolve()
    d=json.loads((p/'inputs/experiment.json').read_text())
    for key in ['quantity','sample_unit','calibration','reduction','uncertainty','comparison']:
        if not isinstance(d.get(key),str) or d[key].strip().lower() in ('','unknown','n/a','tbd','none'):raise ValueError('Explain '+key)
    for k in ['series','sources']:
        if not isinstance(d.get(k),list) or not d[k]:raise ValueError('Missing '+k)
    by_source={}
    for row in d['series']:
        if 'xy' in row:
            spec=row['xy']
            if (not isinstance(spec,dict) or any(not isinstance(spec.get(k),str) or not spec[k].strip()
                                                for k in ('source','x','y'))):
                raise ValueError('Specify xy.source, xy.x and xy.y for the series')
            path=spec['source']
            if path not in d['sources'] or Path(path).suffix.casefold()!='.csv':
                raise ValueError('Declare the CSV source of each mapped series')
            by_source.setdefault(path,[]).append((row['name'],spec['x'],spec['y']))
    report=[]
    for rel in d['sources']:
        file=(p/rel).resolve()
        if not file.is_relative_to(p/'inputs') or not file.is_file() or not file.stat().st_size or file==p/'inputs/experiment.json':raise ValueError('Missing data file '+str(rel))
        if file.suffix.casefold()=='.csv':
            expected=d.get('columns',{}).get(rel)
            if not isinstance(expected,list) or not expected or not all(isinstance(c,str) and c.strip() for c in expected):
                raise ValueError('Declare required CSV columns for '+rel)
            with file.open(encoding='utf-8-sig',newline='') as f:
                reader=csv.reader(f)
                header=next(reader,[])
                if (len(set(header))!=len(header) or len(set(expected))!=len(expected)
                        or not set(expected).issubset(header)):raise ValueError('Missing or ambiguous CSV columns in '+rel)
                used=[header.index(c) for c in expected]
                mapped=by_source.get(rel,[])
                if not mapped and len(expected)==2:
                    mapped=[(rel,*expected)]
                pairs=[]
                for name,x,y in mapped:
                    if x not in expected or y not in expected or x==y:
                        raise ValueError('Map two distinct declared columns for '+name)
                    pairs.append((name,header.index(x),header.index(y)))
                counts=[0]*len(pairs)
                total=0
                seen=set()
                for line in reader:
                    if not line:continue
                    if len(line)!=len(header):raise ValueError('Irregular row in '+rel)
                    total+=1
                    present={c for c in used if line[c].strip().casefold() not in ('','nan','na','null','n/a')}
                    seen.update(present)
                    for i,(name,x,y) in enumerate(pairs):
                        if x in present and y in present:
                            if rel in by_source or {header[x].lower(),header[y].lower()}=={'x','y'}:
                                if not all(np.isfinite(float(line[c])) for c in (x,y)):
                                    raise ValueError('Nonfinite coordinate pair for '+name)
                            counts[i]+=1
                if seen!=set(used):raise ValueError('Empty CSV data or column in '+rel)
                for (name,_,_),count in zip(pairs,counts):
                    if not count:raise ValueError('No jointly observed coordinate pair for '+name)
                    report.append(f'{name} raw={total}, paired={count}, incomplete={total-count}.')
                if not pairs:report.append(f'{rel} column coverage only. Supply series.xy for a paired-row check.')
    names=set(); cues=set()
    for row in d['series']:
        name,role,cue=[row[k].casefold().strip() for k in ('name','role','cue')]
        if not name or not role or not cue or name in names or cue in cues or is_color_like(cue) or cue in ('color','colour','none'):raise ValueError('Use distinct names and identifiable non-colour cues or positions')
        names.add(name);cues.add(cue)
        r,g,b,alpha=to_rgba(row['colour'])
        if alpha<1 or (r,g,b)==(1.,1.,1.):raise ValueError('Use opaque visible series ink on white')
    return ' '.join(['Source paths and series metadata checked.',*report,
                     'Inspect the acquisition protocol and printed marks independently.'])
if __name__=='__main__':print(verify(sys.argv[1]))

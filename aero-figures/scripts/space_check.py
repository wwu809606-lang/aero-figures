"""Locate unused white paper on a rendered PDF. Measurements are prompts, not grades."""
import argparse
import math
import re
import json
from pathlib import Path
import fitz
import numpy as np


def _bands(occupied, mm):
    indices = np.flatnonzero(np.diff(np.r_[True, occupied, True])).reshape(-1, 2)
    return [{'start_mm': round(a * mm, 2), 'end_mm': round(b * mm, 2),
             'gap_mm': round((b - a) * mm, 2)} for a, b in indices
            if a > 0 and b < len(occupied) and (b - a) * mm >= 1.0]


def panel_candidates(lines):
    """Check visible label prefixes across font runs. Never infer the role of bare variables."""
    found = []
    for line in lines:
        spans = [s for s in line['spans'] if s.get('alpha', 255) > 0]
        text = ''.join(s['text'] for s in spans)
        m = re.match(r'\s*([（(]\s*[A-Za-z]\s*[）)])', text)
        if not m:
            continue
        pos = 0
        parts = []
        for s in spans:
            end = pos + len(s['text'])
            if pos < m.end(1) and end > m.start(1) and s['text'].strip():
                parts.append(s)
            pos = end
        found.append(dict(label=m[1], size_pt=parts[0].get('size',0),
                          origin_pt=[round(v,3) for v in parts[0].get('origin',line['bbox'][:2])], xy_pt=[round(v, 2) for v in line['bbox'][:2]],
                          fonts=list(dict.fromkeys(s['font'] for s in parts)),
                          italic=any(s['flags'] & 2 or re.search('italic|oblique',s['font'],re.I) for s in parts),
                          bold=any(s['flags'] & 16 for s in parts)))
    return found


def panel_grid(tags):
    """Find likely complete rows. Skip ambiguous arrays and repeated inset labels."""
    groups = []
    for item in sorted(tags, key=lambda t: t['origin_pt'][1]):
        y = item['origin_pt'][1]
        if not groups or y - groups[-1][0]['origin_pt'][1] > item['size_pt'] * .6:
            groups.append([])
        groups[-1].append(item)
    rows = [sorted(g, key=lambda t: t['origin_pt'][0]) for g in groups if len(g)>1]
    if len(rows)<2 or len({len(row) for row in rows}) != 1:
        return None
    labels = [[t['label'] for t in row] for row in rows]
    unique = {t['label'] for row in rows for t in row}
    if len(unique) != sum(map(len, rows)) or unique != {t['label'] for t in tags}:
        return None
    def spread(items, axis):
        values = [i['origin_pt'][axis] for i in items]
        return round((max(values)-min(values))*25.4/72, 2)
    return dict(rows=labels, column_spread_mm=[spread(col,0) for col in zip(*rows)],
                row_spread_mm=[spread(row,1) for row in rows])


def whitespace_limits(stats):
    caps = dict(margin_mm=3.5, gutter_mm=5.0, local_review_pct=30.)
    over = {}
    for side, size in stats['margins_mm'].items():
        if size > caps['margin_mm']:
            over['margin_'+side] = dict(size_mm=size, side=side)
    for axis in ('horizontal', 'vertical'):
        for index, band in enumerate(stats[axis+'_bands'], 1):
            if band['gap_mm'] > caps['gutter_mm']:
                over[axis+'_'+str(index)] = band
    return dict(defaults=caps, excess=over,
                local_review=stats.get('blank_6mm_window_pct', 0) >= caps['local_review_pct'])


def enforce(stats, plan, need):
    need(not stats['empty'], 'Empty page')
    excess = stats['limits']['excess']
    reasons = plan.get('space_exceptions', {})
    need(isinstance(reasons,dict) and set(reasons)==set(excess),
         'Reflow unused whitespace or document each protected gap in plan.space_exceptions. '
         'Remove stale reasons. Current excess: '+str(excess))
    for item, reason in reasons.items():
        need(isinstance(reason,str) and bool(reason.strip()), 'Missing reason for '+item)


def _strip_frame(mask, ppm):
    """Suppress thin, long strokes near crop edges, keeping the original denominator."""
    strokes = []
    for plane in (mask, mask.T):
        # A title can interrupt a frame in the middle. Check both surviving ends.
        n = plane.shape[1]
        q = max(1, n//4)
        ends = np.minimum(plane[:, :q].sum(1), plane[:, -q:].sum(1))
        count = plane.sum(1)
        dense = (count > .62*n) | ((count > .28*n) & (ends > .36*q))
        for a, b in np.flatnonzero(np.diff(np.r_[False, dense, False])).reshape(-1, 2):
            if min(a, len(plane)-b) <= .16*len(plane) and b-a <= max(2, .8*ppm):
                strokes.append(plane[max(0, a-1):b+1])
    if len(strokes) > 1:
        for stroke in strokes:
            stroke[:] = False


def _hole(mask, ppm, bounds):
    """Largest blank rectangle inside the mark envelope on a bounded occupancy grid."""
    x, y, u, v = bounds
    if min(u-x, v-y) < 6*ppm:
        return None
    step = max(1, math.ceil(max(u-x, v-y)/48))
    rows = np.logical_or.reduceat(mask[y:v, x:u], np.arange(0, v-y, step), axis=0)
    grid = np.logical_or.reduceat(rows, np.arange(0, u-x, step), axis=1)
    heights = np.zeros(grid.shape[1]+1, dtype=int)
    best, box = .24 * mask.size, None
    for j, occupied in enumerate(grid, 1):
        heights[:-1] = np.where(occupied, 0, heights[:-1]+1)
        stack = []
        for i, height in enumerate(heights.tolist()):
            start = i
            while stack and stack[-1][1] > height:
                start, count = stack.pop()
                left, top = x + start*step, y + (j-count)*step
                right, bottom = min(u, x+i*step), min(v, y+j*step)
                w, h = right-left, bottom-top
                if w*h > best and min(w, h) >= 6*ppm:
                    best = w*h
                    box = [round(t/ppm, 1) for t in (left, top, right, bottom)]
            if height and (not stack or stack[-1][1] < height):
                stack.append((start, height))
    return box


def _footprint(mask, ppm, flags, prefix=''):
    """Estimate occupied spans, never an ink-area target. Trim isolated edge noise."""
    h, w = mask.shape
    if not mask.any():
        flags.append(prefix+'no_body')
        return dict(span_pct=[0, 0])
    def extent(counts):
        sums = counts.cumsum()
        lo, hi = sums.searchsorted(sums[-1]*np.array([.01, .99]))
        return int(lo), int(hi)+1
    x, u = extent(mask.sum(0))
    y, v = extent(mask.sum(1))
    a, b = u-x, v-y
    fit = a/w, b/h
    gaps = x, y, w-u, h-v
    out = dict(span_pct=[round(t*100, 1) for t in fit],
               gap_ltrb_mm=[round(t/ppm, 1) for t in gaps])
    # A long, thin section may fill just one axis. Preserve its true aspect.
    slender = max(a, b) >= 4*min(a, b) and max(fit) >= .65
    if not slender and max(fit) < (.72 if prefix else .60) and min(w-a, h-b) >= 3*ppm:
        flags.append(prefix+('padding' if prefix else 'small_body'))
    elif not slender and min(fit) < .38 and max(w-a, h-b) >= 8*ppm:
        flags.append(prefix+'aspect')
    elif any(max(l, r) >= max(.30*d, 4*ppm) and abs(l-r) >= .20*d
             for l, r, d in ((x, w-u, w), (y, h-v, h))):
        flags.append(prefix+'edge_gap')
    if not prefix:
        hole = _hole(mask, ppm, (x, y, u, v))
        if hole:
            flags.append('hole')
            out['hole_ltrb_mm'] = hole
    return out


def _views(mask, ppm, plan, placements, spans):
    """Mask live labels once. All boxes are measured on the same printed composite."""
    height, width = mask.shape
    scale = ppm*25.4/72
    def pixels(box, sx=scale, sy=scale, pad=0):
        x, y, u, v = box
        return (max(0, math.floor(x*sx)-pad), max(0, math.floor(y*sy)-pad),
                min(width, math.ceil(u*sx)+pad), min(height, math.ceil(v*sy)+pad))
    for span in spans:
        x, y, u, v = pixels(span['bbox'], pad=1)
        if x < u and y < v:
            mask[y:v, x:u] = False
    views = {}
    for view in plan.get('subfigures', []):
        if not view.get('use'):
            continue
        key = view['key']
        x, y, u, v = pixels(view['crop'], width, height)
        body = mask[y:v, x:u].copy()
        _strip_frame(body, ppm)
        flags = []
        row = _footprint(body, ppm, flags)
        views[key] = dict(row, flags=flags, size_mm=[round(d/ppm, 1) for d in (u-x, v-y)])
        art = []
        for item in placements or ():
            if item['view'] != key:
                continue
            l, t, r, b = pixels(item['bbox_pt'])
            l, t, r, b = max(x, l), max(y, t), min(u, r), min(v, b)
            region = body[t-y:b-y, l-x:r-x].copy()
            _strip_frame(region, ppm)
            part = _footprint(region, ppm, flags, f'art{len(art)+1}.')
            share = [round(p*d/total, 1) for p, d, total in zip(
                part['span_pct'], (r-l, b-t), (u-x, v-y))]
            art.append(dict(part, file=item['file'], view_pct=share,
                            box_ltrb_mm=[round(q/ppm, 1) for q in (l-x, t-y, r-x, b-y)]))
        if art:
            views[key]['art'] = art
            # Leaders or a far-away key can otherwise make a tiny illustration look full.
            if not flags and all(max(a['view_pct']) < 42 for a in art) and sum(
                    math.prod(a['view_pct']) for a in art) < 1600:
                flags.append('small_art')
    return views


def measure(page, plan=None, placements=None):
    """Threshold the printed composite. Axes descend from the top left."""
    w,h = np.array([page.rect.width, page.rect.height]) * 25.4 / 72
    # Cap memory on posters. At manuscript sizes one pixel is 0.1 mm.
    ppm = min(10., 3000/max(w,h))
    pix = page.get_pixmap(matrix=fitz.Matrix(ppm*25.4/72,ppm*25.4/72),
                          colorspace=fitz.csRGB,alpha=False)
    rgb = np.frombuffer(pix.samples_mv, np.uint8).reshape(pix.height,pix.width,3)
    darkest = rgb.min(axis=-1)
    ink = darkest < 239
    rows,cols = ink.any(axis=1),ink.any(axis=0)
    out = dict(size_mm=[round(w,2),round(h,2)], pixels_per_mm=round(ppm,3),
               empty=not bool(rows.any()),
               scope='White paper only. Any RGB channel below 239 counts as ink. '
                     'Full-width and full-height gaps >= 1 mm start at top or left. '
                     'Grid rules, faint fills and text change these values. No quality threshold.')
    # Live text only. Ignore fully hidden spans. RGB is the encoded colour,
    # not the antialiased edge pixels of a raster proof.
    lines=[ln for b in page.get_text('dict',flags=0)['blocks'] for ln in b.get('lines',[])]
    spans=[span for ln in lines for span in ln['spans']
           if span.get('alpha',255)>0 and span['text'].strip()]
    flagged=[s for s in spans if s['color']!=0 or s.get('alpha',255)<255]
    out['type_check']=dict(spans=len(spans),nonblack=len(flagged),examples=[
        dict(label=s['text'][:55],rgb=f"#{s['color']:06x}",alpha=s.get('alpha',255),
             xy_pt=[round(v,2) for v in s['bbox'][:2]]) for s in flagged[:8]])
    out['type_check']['panel_candidates']=panel_candidates(lines)
    grid=panel_grid(out['type_check']['panel_candidates'])
    if grid:
        out['panel_grid']=grid
    if plan and plan.get('subfigures'):
        from content_design import explanatory
        if explanatory(plan):
            out['views'] = _views(darkest < 224, ppm, plan, placements, spans)
    del darkest
    if out['empty']:
        return out
    x,y=np.flatnonzero(cols),np.flatnonzero(rows)
    out['margins_mm'] = {k:round(float(v)/ppm,2) for k,v in zip(
        ('left','top','right','bottom'),(x[0],y[0],pix.width-1-x[-1],pix.height-1-y[-1]))}
    out['horizontal_bands'] = _bands(rows,1/ppm)
    out['vertical_bands'] = _bands(cols,1/ppm)
    # Integral image counts centres of fully blank 6 mm square windows.
    n = max(1, round(6*ppm))
    if n <= min(ink.shape):
        sums=np.pad(ink,((1,0),(1,0))).cumsum(0,dtype=np.int32).cumsum(1,dtype=np.int32)
        empty = (sums[n:,n:]-sums[:-n,n:]-sums[n:,:-n]+sums[:-n,:-n]) == 0
        out['blank_6mm_window_pct']=round(float(empty.mean()*100),2)
    out['limits']=whitespace_limits(out)
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths',nargs='+',type=Path)
    for path in parser.parse_args().paths:
        with fitz.open(path) as doc:
            if len(doc)!=1:
                parser.error('Use a single-page figure PDF')
            print(json.dumps(dict(file=path.name,**measure(doc[0])),ensure_ascii=False,indent=2))

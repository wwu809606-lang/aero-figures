"""Compare an ordered physical section with its PDF line vertices, in print mm.

Use only for matching 2-D samples in the same order and an orthographic, uniformly
scaled drawing. Inputs are Cartesian, PDF y is down. Two distinct corresponding
landmarks determine translation, uniform scale and rotation. No best-fit warping.
"""
import argparse
import json
import numpy as np


def read_paths(page, indices):
    """Join specified stroked polylines in drawing order. Never infer a contour."""
    paths = page.get_drawings()
    vertices = []
    for i in indices:
        if not 0 <= i < len(paths):
            raise ValueError('Inspect path indices for this PDF version')
        path = paths[i]
        if path['type'] not in ('s','fs') or path.get('stroke_opacity',1) <= 0:
            raise ValueError('Use the stroked outline, not a fill or hidden path')
        for item in path['items']:
            if item[0] != 'l':
                raise ValueError('Expected line vertices, no curves or compound paths')
            start, end = tuple(item[1]), tuple(item[2])
            if vertices and not np.allclose(start, vertices[-1], atol=1e-4, rtol=0):
                raise ValueError('Non-contiguous paths or reversed traversal')
            if not vertices:
                vertices.append(start)
            vertices.append(end)
    return np.asarray(vertices, dtype=float)


def compare(source, pdf_points, anchors):
    """Return pointwise discrepancies. Anchors index the same rows in both arrays."""
    a, b = (np.asarray(x, dtype=float) for x in (source, pdf_points))
    if a.ndim != 2 or a.shape[1] != 2 or len(a)<3 or b.shape != a.shape:
        raise ValueError('Require equal ordered N x 2 arrays of at least three vertices')
    if not (np.isfinite(a).all() and np.isfinite(b).all()):
        raise ValueError('Non-finite geometry')
    i, j = anchors
    if not (0 <= i < len(a) and 0 <= j < len(a)):
        raise ValueError('Invalid anchor indices')
    z = a[:,0] + 1j*a[:,1]
    w = (b[:,0] - 1j*b[:,1]) * 25.4/72
    if z[i] == z[j] or w[i] == w[j]:
        raise ValueError('Use two distinct landmarks such as leading and trailing edges')
    scale = (w[j]-w[i])/(z[j]-z[i])
    dist = np.abs((w-w[i]) - (z-z[i])*scale)
    return dict(vertices=len(z),mm_per_unit=float(abs(scale)),rotation_deg=float(np.angle(scale,deg=True)),
                largest_error_mm=float(dist.max()),worst_index=int(np.argmax(dist)),
                rms_error_mm=float(np.sqrt(np.mean(dist**2))))


def main():
    import fitz
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('pdf')
    cli.add_argument('xy',nargs='?',help='Two whitespace-delimited columns, # comments')
    cli.add_argument('--paths',type=int,nargs='+')
    cli.add_argument('--anchors',type=int,nargs=2)
    cli.add_argument('--page',type=int,default=1)
    cli.add_argument('--list',action='store_true',help='List stroked line paths and boxes in PDF points')
    args=cli.parse_args()
    with fitz.open(args.pdf) as doc:
        if not 1 <= args.page <= len(doc):
            cli.error('Invalid page')
        page=doc[args.page-1]
        if args.list:
            for i,p in enumerate(page.get_drawings()):
                if p['type'] in ('s','fs') and len(p['items'])>1 and all(v[0]=='l' for v in p['items']):
                    print(i,len(p['items']),[round(x,2) for x in p['rect']])
            return
        if not (args.xy and args.paths and args.anchors):
            cli.error('Supply xy, --paths and --anchors or use --list')
        print(json.dumps(compare(np.loadtxt(args.xy),read_paths(page,args.paths),args.anchors),indent=2))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Optional grey proof probe for opaque field levels or line and marker colours.

Examples:
  contrast_check.py --cmap RdBu_r --signed
  contrast_check.py --colors '#2166ac' '#f7f7f7' '#b2182b' --levels -2 0 2 --signed
  contrast_check.py --marks '#205F95' '#B44926' --background white
"""
import argparse
import math
from itertools import combinations

import fitz
from matplotlib import colormaps
from matplotlib.colors import to_hex, to_rgba


def grey_samples(colors):
    """Use the same DeviceRGB to csGRAY renderer as the PDF proof."""
    with fitz.open() as doc:
        page = doc.new_page(width=len(colors), height=1)
        strip = page.new_shape()
        for i, color in enumerate(colors):
            r, g, b, a = to_rgba(color)
            if a != 1:
                raise ValueError('Supply opaque colours sampled after compositing')
            strip.draw_rect((i, 0, i + 1, 1))
            strip.finish(color=None, fill=(r, g, b))
        strip.commit()
        return list(page.get_pixmap(colorspace=fitz.csGRAY, alpha=False).samples)


def report(args):
    marks = args.marks is not None
    if args.background is not None and not marks:
        raise ValueError('--background applies to --marks')
    if marks and (args.signed or args.levels is not None):
        raise ValueError('Specify levels and signs for fields only')
    if args.cmap is not None:
        if args.levels is not None:
            raise ValueError('For physical levels use --colors with actual mapped samples')
        if args.cmap not in colormaps:
            raise ValueError(f'Unknown Matplotlib map {args.cmap!r}')
        cmap = colormaps[args.cmap]
        colors = [cmap(i / 8) for i in range(9)]
    elif marks:
        colors = [*args.marks, args.background if args.background is not None else 'white']
    else:
        colors = args.colors
    n = len(colors)
    if n < 2:
        raise ValueError('Supply at least two field samples')
    if not 0 <= args.gap <= 255:
        raise ValueError('Choose a gap in [0, 255]')

    if marks:
        labels = [f'mark{i+1}' for i in range(n - 1)] + ['ground']
        mode = 'marks'
    else:
        levels = args.levels
        mode = 'supplied levels'
        if levels is None:
            if args.colors is not None and args.signed:
                raise ValueError('Supply --levels for signed --colors')
            levels = [(2*i/(n-1)-1 if args.signed else i/(n-1)) for i in range(n)]
            mode = 'normalized samples'
        if (len(levels) != n or not all(map(math.isfinite, levels))
                or any(a >= b for a, b in zip(levels, levels[1:]))):
            raise ValueError('Supply one finite, strictly increasing level per colour')
        if args.signed and not levels[0] < 0 < levels[-1]:
            raise ValueError('Signed samples must span zero')
        labels = [str(x) for x in levels]

    grey = grey_samples(colors)
    lines = [f'{args.cmap or "Custom"} {mode} | MuPDF grey 0–255 | review gap <= {args.gap}',
             '  '.join(f'{label} {to_hex(color)}={g}' for label, color, g in zip(labels, colors, grey))]
    if not marks:
        groups = [('scale', grey)]
        if args.signed:
            groups = [('nonpositive levels', [g for x, g in zip(levels, grey) if x <= 0]),
                      ('nonnegative levels', [g for x, g in zip(levels, grey) if x >= 0])]
        for branch, values in groups:
            steps = [b - a for a, b in zip(values, values[1:])]
            if steps and min(steps) < 0 < max(steps):
                lines.append(f'Review grey order reversal on {branch}.')

    pairs = {}
    for i, j in combinations(range(n), 2):
        gap = abs(grey[i] - grey[j])
        if gap > args.gap:
            continue
        kind = 'levels'
        if marks:
            kind = 'mark vs ground' if j == n - 1 else 'marks'
        elif args.signed and levels[i] < 0 < levels[j]:
            kind = 'opposite signs'
            if math.isclose(-levels[i], levels[j]):
                kind += ' at equal magnitude'
        pairs.setdefault(kind, []).append((gap, labels[i], labels[j]))
    for kind, hits in pairs.items():
        examples = ', '.join(f'{a} vs {b} (gap {gap})' for gap, a, b in sorted(hits)[:5])
        count = f'{len(hits)} pairs, closest five shown' if len(hits) > 5 else str(len(hits))
        lines.append(f'Review {kind} ({count}): {examples}')
    if not pairs:
        lines.append('No close pair among these samples at this setting.')
    if marks:
        lines.append('Check line patterns, marker shapes and edges against the actual ground.')
    else:
        lines.append('Where levels matter, check labelled contours or sign marks on the field.')
    lines.append('Heuristic only. Inspect the final grey proof at print size for unsampled colours, '
                 'overlap, stroke width and other cues.')
    return '\n'.join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument('--cmap', help='Matplotlib map sampled at nine evenly spaced LUT positions')
    source.add_argument('--colors', nargs='+', help='Ordered opaque field colours from the actual mapping')
    source.add_argument('--marks', nargs='+', help='Opaque line or marker colours')
    p.add_argument('--background', help='Ground for marks (default white)')
    p.add_argument('--levels', type=float, nargs='+', help='Increasing values corresponding to --colors')
    p.add_argument('--signed', action='store_true', help='Compare across zero (--cmap assumes symmetric -1 to 1)')
    p.add_argument('--gap', type=int, default=10, help='Flag grey gaps up to this many codes (default 10)')
    try:
        print(report(p.parse_args(argv)))
    except ValueError as err:
        p.error(str(err))


if __name__ == '__main__':
    main()

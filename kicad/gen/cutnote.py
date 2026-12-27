#!/usr/bin/env python3
"""The note on each laser-cutting file: what it is cut from, and what the colours mean.

Colour stays with the operation, as in every cut file here: red is cut, blue is not
(labels and reference outlines). The material and thickness are written out in blue.

    stamp(svg, name, material)            add the note under the drawing (the page grows)
    stamp(svg, name, material, at=(x, y)) add it at a free place on a sheet of fixed size

    cutnote.py cabinet                    put the note on the hand-drawn cabinet.svg

The note is one group, id "cut-note"; stamping again replaces it."""
import os
import re
import sys

BLUE = '#0000ff'
SIZE, LEAD = 4.0, 5.6            # text height and line spacing, mm
ACRYLIC = '3 mm acrylic'


def lines_for(name, material, more=()):
    return [name, 'MATERIAL: ' + material] + list(more) + [
        'Red lines: cut.', 'Blue (labels, dashed outlines, this note): do not cut.']


def stamp(svg, name, material, more=(), at=None):
    svg = re.sub(r'<g id="cut-note".*?</g>\n?', '', svg, flags=re.S)
    text = lines_for(name, material, more)
    if at is None:
        m = re.search(r'height="([\d.]+)mm" viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
        h = float(m.group(3))
        # a page already grown for an earlier note is cut back to its drawing first
        g = re.search(r'data-drawing-height="([\d.]+)"', svg)
        h = float(g.group(1)) if g else h
        new = h + LEAD * len(text) + 4
        svg = re.sub(r' data-drawing-height="[\d.]+"', '', svg)
        svg = svg.replace(m.group(0), 'height="%gmm" viewBox="0 0 %s %g" data-drawing-height="%g"' % (
            new, m.group(2), new, h), 1)
        x, y = 6.0, h + 2
    else:
        x, y = at
    out = ['<g id="cut-note" style="font:%gpx sans-serif;fill:%s;stroke:none">' % (SIZE, BLUE)]
    for i, t in enumerate(text):
        out.append('<text x="%.1f" y="%.1f"%s>%s</text>' % (
            x, y + LEAD * (i + 1), ' style="font-weight:bold"' if i < 2 else '', t))
    out.append('</g>\n')
    return svg.replace('</svg>', '\n'.join(out) + '</svg>')


if __name__ == '__main__':
    if sys.argv[1:] == ['cabinet']:
        p = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'cabinet.svg'))
        s = stamp(open(p).read(), 'cabinet.svg: Discrete 15 cabinet', '6.12 mm plywood (measured)',
                  ('Finger joints are drawn 6.10 mm deep.', 'Sheet 1219.2 x 609.6 mm.'), at=(1100.0, 400.0))
        open(p, 'w').write(s)
        print('wrote %s' % p)

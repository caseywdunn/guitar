"""Draw the bench test stand for the amp panel (test_stand.svg in the repo root).

Run:  python3 teststand.py
Two identical feet cut from 3 mm sheet. Each stands behind one end of the
panel, at right angles to it, and is held by two M4 screws through the
panel's own corner mounting holes into captive nuts in the foot. The panel
then stands upright on the bench with the boards level behind it, clear of
the bench, with both sides of the boards and the back edge open for probes.
Nothing on the panel is changed: the same holes later take the cabinet screws.

Same conventions as cabinet.svg: red is cut, blue is not, and the outline is
drawn 0.127 mm oversize so the cut part comes out at nominal size.

Foot coordinates: u = distance behind the panel's rear face, v = height above
the panel's centre line.
"""
import os
import layout as L
from brackets import grow, KERF

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'test_stand.svg'))
LIFT = 15.0            # panel's bottom edge above the bench
TOE = 45.0             # foot reaches this far in front of the panel's front face
HEEL = 150.0           # and this far behind its rear face
SLOT_W, SLOT_L = 4.2, 13.0           # M4 x 12 screw
NUT_W, NUT_T, NUT_AT = 7.2, 3.4, 4.5  # M4 hex nut, 7 mm across flats


def foot():
    half = L.PANEL_H / 2
    base = -half - LIFT
    # a low rail along the bench and a post against the panel, so the foot does not
    # screen the side of the board from probes
    pts = [(-L.PANEL_T - TOE, base), (HEEL, base), (HEEL, base + 18), (75, base + 18),
           (24, 5), (24, half), (0, half)]
    h, n = SLOT_W / 2, NUT_W / 2
    for v in (L.SCREW_DY / 2, -L.SCREW_DY / 2):        # down the edge against the panel
        pts += [(0, v + h), (NUT_AT, v + h), (NUT_AT, v + n), (NUT_AT + NUT_T, v + n),
                (NUT_AT + NUT_T, v + h), (SLOT_L, v + h), (SLOT_L, v - h),
                (NUT_AT + NUT_T, v - h), (NUT_AT + NUT_T, v - n), (NUT_AT, v - n),
                (NUT_AT, v - h), (0, v - h)]
    # a ledge under the panel's bottom edge, then the toe in front of it
    pts += [(0, -half - 1.0), (-L.PANEL_T - TOE, -half - 1.0)]
    return pts


def main():
    pts = grow(foot(), KERF / 2)
    el = []
    w = L.PANEL_T + TOE + HEEL + 16
    hh = L.PANEL_H + LIFT + 12
    for k in range(2):
        ox, oy = 8 + L.PANEL_T + TOE, 6 + L.PANEL_H / 2 + k * hh
        el.append('<path d="M%s Z"/>' % ' L'.join('%.3f,%.3f' % (ox + u, oy - v) for u, v in pts))
        el.append('<text x="%.1f" y="%.1f" class="lbl" style="font-size:4px">test stand foot %d of 2</text>'
                  % (ox + 30, oy + 30, k + 1))
        el.append('<path class="ref" d="M%.3f,%.3f v%.3f h%.3f v%.3f"/>'
                  % (ox, oy - L.PANEL_H / 2, L.PANEL_H, -L.PANEL_T, -L.PANEL_H))
        el.append('<text x="%.1f" y="%.1f" class="lbl" style="font-size:3px">panel (reference)</text>'
                  % (ox - 40, oy - 20))
    y = 2 * hh + 6
    for i, t in enumerate(('3 mm sheet. One foot behind each end of the panel, on the corner screw holes.',
                           '4 M4 x 12 screws and 4 M4 nuts. The panel sits %d mm above the bench.' % LIFT)):
        el.append('<text x="8" y="%.1f" class="lbl" style="font-size:3.5px">%s</text>' % (y + 5 * i, t))
    h = y + 10
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g">\n'
           '<style>path{fill:none;stroke:#ff0000;stroke-width:0.2}'
           '.ref{stroke:#0000ff;stroke-dasharray:2 1}'
           '.lbl{font-family:sans-serif;fill:#0000ff}</style>\n%s\n</svg>\n') % (w, h, w, h, '\n'.join(el))
    open(OUT, 'w').write(svg)
    print('wrote', OUT)


if __name__ == '__main__':
    main()

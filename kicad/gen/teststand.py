"""Draw the bench test stand for the amp panel (test_stand.svg in the repo root).

Run:  python3 teststand.py
Two identical feet and a cross rail cut from 3 mm sheet. The rail drops into
half-depth slots at the back of the feet and holds them square and apart.
A front brace lies flat behind the bottom of the panel, tabbed through both
feet, with a slot for the panel's bottom centre screw: that screw cannot
move sideways in it, so the panel is located sideways on the stand.
Each foot stands behind one end of the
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
RAIL_U = 130.0         # cross rail: this far behind the panel, behind the boards
RAIL_L = 2 * L.SCREW_DX + 30.0
SHEET = 3.0
BRACE_D = 34.0         # front brace: depth behind the panel
BRACE_TAB = (20.0, 30.0)   # its end tabs, as distances behind the panel


def foot():
    half = L.PANEL_H / 2
    base = -half - LIFT
    # a low rail along the bench and a post against the panel, so the foot does not
    # screen the side of the board from probes
    s = SHEET / 2
    pts = [(-L.PANEL_T - TOE, base), (HEEL, base), (HEEL, base + 18),
           # half-depth slot for the cross rail, which keeps the feet square and apart
           (RAIL_U + s, base + 18), (RAIL_U + s, base + 9), (RAIL_U - s, base + 9), (RAIL_U - s, base + 18),
           (75, base + 18),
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


def rail():
    """Cross rail, drawn with its slots downward: (distance along, height)."""
    s, h = SHEET / 2, RAIL_L / 2
    return [(-h, 18), (h, 18), (h, 0), (L.SCREW_DX + s, 0), (L.SCREW_DX + s, 9), (L.SCREW_DX - s, 9),
            (L.SCREW_DX - s, 0), (-L.SCREW_DX + s, 0), (-L.SCREW_DX + s, 9), (-L.SCREW_DX - s, 9),
            (-L.SCREW_DX - s, 0), (-h, 0)]


def brace():
    """Front brace, lying flat behind the panel at the height of the bottom screws:
    (position along the panel, distance behind it). The slot takes the bottom centre
    screw; its walls stop the panel moving sideways. Tabs go through the feet."""
    e, o = L.SCREW_DX - SHEET / 2, L.SCREW_DX + SHEET / 2
    h, n = SLOT_W / 2, NUT_W / 2
    (a, b), d = BRACE_TAB, BRACE_D
    return [(-e, 0), (-h, 0), (-h, NUT_AT), (-n, NUT_AT), (-n, NUT_AT + NUT_T), (-h, NUT_AT + NUT_T),
            (-h, SLOT_L), (h, SLOT_L), (h, NUT_AT + NUT_T), (n, NUT_AT + NUT_T), (n, NUT_AT), (h, NUT_AT),
            (h, 0), (e, 0), (e, a), (o, a), (o, b), (e, b), (e, d), (-e, d), (-e, b), (-o, b), (-o, a), (-e, a)]


def main():
    pts = grow(foot(), KERF / 2)
    el = []
    w = max(L.PANEL_T + TOE + HEEL + 16, RAIL_L + 16)
    hh = L.PANEL_H + LIFT + 12
    for k in range(2):
        ox, oy = 8 + L.PANEL_T + TOE, 6 + L.PANEL_H / 2 + k * hh
        el.append('<path d="M%s Z"/>' % ' L'.join('%.3f,%.3f' % (ox + u, oy - v) for u, v in pts))
        k2 = KERF / 2                                # slot for the front brace's tab
        a, b, v0 = BRACE_TAB[0] + k2, BRACE_TAB[1] - k2, -L.SCREW_DY / 2
        el.append('<path d="M%.3f,%.3f H%.3f V%.3f H%.3f Z"/>' % (
            ox + a, oy - v0 - SHEET / 2 + k2, ox + b, oy - v0 + SHEET / 2 - k2, ox + a))
        el.append('<text x="%.1f" y="%.1f" class="lbl" style="font-size:4px">test stand foot %d of 2</text>'
                  % (ox + 30, oy + 30, k + 1))
        el.append('<path class="ref" d="M%.3f,%.3f v%.3f h%.3f v%.3f"/>'
                  % (ox, oy - L.PANEL_H / 2, L.PANEL_H, -L.PANEL_T, -L.PANEL_H))
        el.append('<text x="%.1f" y="%.1f" class="lbl" style="font-size:3px">panel (reference)</text>'
                  % (ox - 40, oy - 20))
    y = 2 * hh + 4
    el.append('<path d="M%s Z"/>' % ' L'.join('%.3f,%.3f' % (8 + RAIL_L / 2 + u, y + 18 - v)
                                               for u, v in grow(rail(), KERF / 2)))
    el.append('<text x="%.1f" y="%.1f" class="lbl" style="font-size:4px">cross rail: slots down, into the slots in the feet</text>'
              % (8 + RAIL_L / 2 - 60, y + 9))
    y += 18 + 6
    el.append('<path d="M%s Z"/>' % ' L'.join('%.3f,%.3f' % (8 + RAIL_L / 2 + x, y + u)
                                               for x, u in grow(brace(), KERF / 2)))
    el.append('<text x="%.1f" y="%.1f" class="lbl" style="font-size:4px">front brace: slotted edge against the panel, tabs through the feet</text>'
              % (8 + RAIL_L / 2 - 120, y + 24))
    y += BRACE_D + 8
    for i, t in enumerate(('3 mm sheet. One foot behind each end of the panel, on the corner screw holes. Fit the brace between the feet first, then the rail.',
                           '5 M4 x 12 screws and 5 M4 nuts. The panel sits %d mm above the bench.' % LIFT)):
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

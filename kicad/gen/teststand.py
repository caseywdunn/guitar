"""Draw the bench test stand for the amp panel (test_stand.svg in the repo root).

Run:  python3 teststand.py
A free-standing cradle in 3 mm sheet: two feet, a sill and a cross rail.
Each foot has a groove that the panel drops into, between a finger in front
of the panel and a full-height post behind it. The sill stands on edge in
the bottom of both grooves, half-lapped into the feet; the panel's bottom
edge rests on it along its whole length, and an ear at each end of the sill
stops the panel sliding sideways. The cross rail drops into half-depth slots
at the back of the feet. Sill and rail hold the feet square and apart.

Nothing has to be screwed: the panel is lifted in and out. For longer use an
M4 screw through each of the panel's upper corner holes goes into a captive
nut in the post. Nothing on the panel is changed. The boards hang level
behind the panel, clear of the bench, with both sides and the back edge open
for probes.

Same conventions as cabinet.svg: red is cut, blue is not, and the outline is
drawn 0.127 mm oversize so the cut part comes out at nominal size.

Foot coordinates: u = distance behind the panel's rear face, v = height above
the panel's centre line.
"""
import os
import layout as L
from brackets import grow, KERF

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'test_stand.svg'))
LIFT = 20.0            # panel's bottom edge above the bench
TOE = 45.0             # foot reaches this far in front of the panel's front face
HEEL = 150.0           # and this far behind its rear face
SLOT_W, SLOT_L = 4.2, 13.0           # M4 x 12 screw
NUT_W, NUT_T, NUT_AT = 7.2, 3.4, 4.5  # M4 hex nut, 7 mm across flats
RAIL_U = 130.0         # cross rail: this far behind the panel, behind the boards
RAIL_L = 2 * L.SCREW_DX + 30.0
SHEET = 3.0
GROOVE = L.PANEL_T + 0.25   # groove the panel drops into
FINGER = 40.0          # the finger in front of the panel rises this far above its bottom edge
FINGER_W = 12.0
LAP = LIFT / 2         # half-lap between the sill and the feet
EAR = 15.0             # sill ears rise this far beside the panel's ends
EAR_W = 8.0
SIDE = 0.4             # clearance between each ear and the panel's end
SILL_L = L.PANEL_W + 2 * (SIDE + EAR_W)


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
    h, n, v = SLOT_W / 2, NUT_W / 2, L.SCREW_DY / 2    # optional screw, upper corner hole
    pts += [(0, v + h), (NUT_AT, v + h), (NUT_AT, v + n), (NUT_AT + NUT_T, v + n),
            (NUT_AT + NUT_T, v + h), (SLOT_L, v + h), (SLOT_L, v - h),
            (NUT_AT + NUT_T, v - h), (NUT_AT + NUT_T, v - n), (NUT_AT, v - n),
            (NUT_AT, v - h), (0, v - h)]
    # the groove: the panel above, the sill in its lower half; then the finger and the toe
    pts += [(0, -half - LAP), (-GROOVE, -half - LAP), (-GROOVE, -half + FINGER),
            (-GROOVE - FINGER_W, -half + FINGER), (-L.PANEL_T - TOE, base + 10)]
    return pts


def rail():
    """Cross rail, drawn with its slots downward: (distance along, height)."""
    s, h = SHEET / 2, RAIL_L / 2
    return [(-h, 18), (h, 18), (h, 0), (L.SCREW_DX + s, 0), (L.SCREW_DX + s, 9), (L.SCREW_DX - s, 9),
            (L.SCREW_DX - s, 0), (-L.SCREW_DX + s, 0), (-L.SCREW_DX + s, 9), (-L.SCREW_DX - s, 9),
            (-L.SCREW_DX - s, 0), (-h, 0)]


def sill():
    """Sill, on edge under the panel: (position along the panel, height above the bench).
    Slots in its bottom edge lap over the feet; the ears hold the panel's ends."""
    s, d, e, p, top = SHEET / 2, L.SCREW_DX, SILL_L / 2, L.PANEL_W / 2 + SIDE, LIFT + EAR
    return [(-e, top), (-p, top), (-p, LIFT), (p, LIFT), (p, top), (e, top), (e, 0),
            (d + s, 0), (d + s, LAP), (d - s, LAP), (d - s, 0),
            (-d + s, 0), (-d + s, LAP), (-d - s, LAP), (-d - s, 0), (-e, 0)]


def main():
    pts = grow(foot(), KERF / 2)
    el = []
    w = max(L.PANEL_T + TOE + HEEL + 16, SILL_L + 16)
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
    y = 2 * hh + 4
    cx = 8 + SILL_L / 2
    el.append('<path d="M%s Z"/>' % ' L'.join('%.3f,%.3f' % (cx + u, y + 18 - v)
                                               for u, v in grow(rail(), KERF / 2)))
    el.append('<text x="%.1f" y="%.1f" class="lbl" style="font-size:4px">cross rail: slots down, into the slots in the feet</text>'
              % (cx - 60, y + 9))
    y += 18 + 6
    el.append('<path d="M%s Z"/>' % ' L'.join('%.3f,%.3f' % (cx + x, y + LIFT + EAR - v)
                                               for x, v in grow(sill(), KERF / 2)))
    el.append('<text x="%.1f" y="%.1f" class="lbl" style="font-size:4px">sill: slots down, into the grooves in the feet; the panel rests on it between the ears</text>'
              % (cx - 110, y + EAR + 9))
    y += LIFT + EAR + 8
    for i, t in enumerate(('3 mm acrylic. Free standing: drop the sill and the rail into the feet, then set the panel in the grooves.',
                           'Optional: an M4 x 12 screw and nut through each upper corner hole of the panel. The panel sits %d mm above the bench.' % LIFT)):
        el.append('<text x="8" y="%.1f" class="lbl" style="font-size:3.5px">%s</text>' % (y + 5 * i, t))
    h = y + 10
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g">\n'
           '<style>path{fill:none;stroke:#ff0000;stroke-width:0.2}'
           '.ref{stroke:#0000ff;stroke-dasharray:2 1}'
           '.lbl{font-family:sans-serif;fill:#0000ff}</style>\n%s\n</svg>\n') % (w, h, w, h, '\n'.join(el))
    import cutnote
    svg = cutnote.stamp(svg, 'test_stand.svg: Discrete 15 bench test stand', cutnote.ACRYLIC,
                        ('Cut sizes allow for a %.3f mm kerf.' % KERF,))
    open(OUT, 'w').write(svg)
    print('wrote', OUT)


if __name__ == '__main__':
    main()

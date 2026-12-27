"""Draw the board support ribs (brackets.svg in the repo root).

Run:  python3 brackets.py
Four ribs cut from 3 mm sheet, the same stock as the panel. Each stands on
edge under a board, at right angles to the panel: two tabs go through slots
in the panel and one M3 screw with a captive nut pulls it tight; the board
screws down into captive nuts in the rib's top edge. Positions come from
layout.py, shared with panel.py (slots) and assembly.py (render).

Same conventions as cabinet.svg: red is cut, blue is not, and the outline is
drawn 0.127 mm oversize so the cut part comes out at nominal size.

Rib coordinates: u = distance behind the panel's rear face, v = distance
below the board's underside.
"""
import os
import layout as L

KERF = 0.127
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'brackets.svg'))
SLOT_W, SLOT_L = 3.0, 9.0          # M3 clearance slot: width, depth from the edge
NUT_W, NUT_T, NUT_AT = 5.6, 2.6, 3.5   # M3 square or hex nut pocket; distance from the edge


def profile(board_depth, screws):
    """Rib outline in (u, v), v drawn downward."""
    depth = board_depth + L.RIB_OVER
    def bottom(u):
        return L.RIB_FRONT + (L.RIB_REAR - L.RIB_FRONT) * u / depth

    def tslot_v(u):                 # slot down from a land at v = 0
        h, n = SLOT_W / 2, NUT_W / 2
        return [(u - h, 0), (u - h, NUT_AT), (u - n, NUT_AT), (u - n, NUT_AT + NUT_T),
                (u - h, NUT_AT + NUT_T), (u - h, SLOT_L), (u + h, SLOT_L),
                (u + h, NUT_AT + NUT_T), (u + n, NUT_AT + NUT_T), (u + n, NUT_AT),
                (u + h, NUT_AT), (u + h, 0)]

    top = []                        # along the top edge, front to back
    front_land = any(s - L.RIB_LAND <= 0 for s in screws)
    top.append((0, 0 if front_land else L.RIB_DROP))
    for s in screws:
        a, b = max(s - L.RIB_LAND, 0), min(s + L.RIB_LAND, depth)
        if a > 0:
            top += [(a, L.RIB_DROP), (a, 0)]
        top += tslot_v(s)
        if b < depth:
            top += [(b, 0), (b, L.RIB_DROP)]
    top.append((depth, 0 if screws[-1] + L.RIB_LAND >= depth else L.RIB_DROP))
    pts = top + [(depth, bottom(depth)), (0, bottom(0))]
    # front edge, bottom to top: tabs through the panel and the panel screw slot
    h, n, v = SLOT_W / 2, NUT_W / 2, L.RIB_SCREW
    slot = [(0, v + h), (NUT_AT, v + h), (NUT_AT, v + n), (NUT_AT + NUT_T, v + n),
            (NUT_AT + NUT_T, v + h), (SLOT_L, v + h), (SLOT_L, v - h),
            (NUT_AT + NUT_T, v - h), (NUT_AT + NUT_T, v - n), (NUT_AT, v - n),
            (NUT_AT, v - h), (0, v - h)]
    (t0a, t0b), (t1a, t1b) = L.RIB_TABS
    pts += [(0, t1b), (-L.PANEL_T, t1b), (-L.PANEL_T, t1a), (0, t1a)]
    pts += slot
    pts += [(0, t0b), (-L.PANEL_T, t0b), (-L.PANEL_T, t0a), (0, t0a)]
    return pts


def grow(pts, d):
    """Offset a simple polygon outward by d (mitred corners)."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    sgn = 1 if area > 0 else -1
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        def normal(a, b):
            dx, dy = b[0] - a[0], b[1] - a[1]
            l = (dx * dx + dy * dy) ** 0.5
            return (sgn * dy / l, -sgn * dx / l)
        n1, n2 = normal(p0, p1), normal(p1, p2)
        k = 1 + n1[0] * n2[0] + n1[1] * n2[1]
        out.append((p1[0] + d * (n1[0] + n2[0]) / k, p1[1] + d * (n1[1] + n2[1]) / k))
    return out


def main():
    el, y, wmax = [], 8.0, 0.0
    for name, board, px, depth, screws in L.RIBS:
        pts = grow(profile(depth, screws), KERF / 2)
        ox, oy = 8.0 + L.PANEL_T, y
        el.append('<path d="M%s Z"/>' % ' L'.join('%.3f,%.3f' % (ox + u, oy + v) for u, v in pts))
        el.append('<text x="%.1f" y="%.1f" class="lbl" style="font-size:3.5px">%s: %s board</text>'
                  % (ox + 18, oy + 15, name, board))
        y += L.RIB_FRONT + 6
        wmax = max(wmax, depth)
    for i, t in enumerate(('3 mm acrylic, same as the panel.', 'Tabs at left go through the panel;',
                           'the board sits on the raised lands on top.',
                           'M3 x 10 screw and M3 nut in every slot: 10 in all.')):
        el.append('<text x="8" y="%.1f" class="lbl" style="font-size:3.5px">%s</text>' % (y + 2 + 5 * i, t))
    w, h = wmax + L.RIB_OVER + 22, y + 23
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g">\n'
           '<style>path{fill:none;stroke:#ff0000;stroke-width:0.2}'
           '.lbl{font-family:sans-serif;fill:#0000ff}</style>\n%s\n</svg>\n') % (w, h, w, h, '\n'.join(el))
    import cutnote
    svg = cutnote.stamp(svg, 'brackets.svg: Discrete 15 board supports, four ribs', cutnote.ACRYLIC,
                        ('Cut sizes allow for a %.3f mm kerf.' % KERF,))
    open(OUT, 'w').write(svg)
    print('wrote', OUT)


if __name__ == '__main__':
    main()

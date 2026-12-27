"""Draw the amp panel cut file (amp_panel.svg in the repo root).

Run:  python3 panel.py
Same conventions as cabinet.svg: red strokes are cuts, blue is not cut
(legends and reference outlines). Cut sizes include the same 0.127 mm kerf
allowance as cabinet.svg: the outline is drawn 0.127 mm larger and every
hole 0.127 mm smaller than nominal. The view is from outside the cabinet.
Positions come from layout.py, shared with the board placement.
"""
import math
import os
import layout as L

KERF = 0.127
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'amp_panel.svg'))
MARGIN = 5.0
CX = MARGIN + (L.PANEL_W + KERF) / 2
CY = MARGIN + (L.PANEL_H + KERF) / 2
TAB_W, TAB_H, TAB_Z = 3.0, 1.8, 6.0      # pot locating tab slot: width, height, distance below the shaft
el = []


def X(px):
    return CX + px


def Y(pz):
    return CY - pz


def hole(px, pz, d):
    el.append('<circle cx="%.3f" cy="%.3f" r="%.3f"/>' % (X(px), Y(pz), (d - KERF) / 2))


def d_hole(px, pz, d, across, flats):
    """Round hole with one or two horizontal flats; `across` is the nominal
    size measured across the flat(s)."""
    r = (d - KERF) / 2
    if flats == 2:
        top = bot = (across - KERF) / 2
    else:
        top, bot = across - d / 2 - KERF / 2, r      # one flat, at the top
    x, y = X(px), Y(pz)
    xt = math.sqrt(r * r - top * top)
    p = 'M%.3f,%.3f L%.3f,%.3f ' % (x - xt, y - top, x + xt, y - top)
    if flats == 2:
        xb = math.sqrt(r * r - bot * bot)
        p += 'A%.3f,%.3f 0 0 1 %.3f,%.3f L%.3f,%.3f A%.3f,%.3f 0 0 1 %.3f,%.3f Z' % (
            r, r, x + xb, y + bot, x - xb, y + bot, r, r, x - xt, y - top)
    else:
        p += 'A%.3f,%.3f 0 1 1 %.3f,%.3f Z' % (r, r, x - xt, y - top)
    el.append('<path d="%s"/>' % p)


def text(px, pz, s, size=4):
    el.append('<text x="%.3f" y="%.3f" class="lbl" text-anchor="middle" '
              'style="font-size:%gpx">%s</text>' % (X(px), Y(pz), size, s))


def ref_rect(px0, pz0, px1, pz1):
    el.append('<rect class="ref" x="%.3f" y="%.3f" width="%.3f" height="%.3f"/>' % (
        X(min(px0, px1)), Y(max(pz0, pz1)), abs(px1 - px0), abs(pz1 - pz0)))


# outline and screw holes
w, h = L.PANEL_W + KERF, L.PANEL_H + KERF
el.append('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" rx="3"/>' % (MARGIN, MARGIN, w, h))
for sx in (-L.SCREW_DX, 0, L.SCREW_DX):
    for sz in (-L.SCREW_DY / 2, L.SCREW_DY / 2):
        hole(sx, sz, L.SCREW_D)

# board-mount parts: pots on the knob line, the jack slightly above it
for ref, px in L.PX.items():
    if ref == 'J1':
        hole(px, L.JACK_AXIS - L.POT_AXIS, 11.4)
    else:
        hole(px, 0, 7.2)
        # The Bourns PTD901 has a locating tab 2.0 mm wide and 0.8 mm thick that stands
        # 0.8 +/- 0.2 mm proud of its mounting face, 6.0 mm below the shaft axis (toward the
        # board). The drawing does not say whether 6.0 is to the tab's centre or an edge, so
        # the slot covers both: 3.0 x 1.8 mm. It lets the pot sit flush, which the board's
        # 5 mm pin setback assumes, and it is hidden by the 18.5 mm knob.
        el.append('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f"/>' % (
            X(px - TAB_W / 2) + KERF / 2, Y(-TAB_Z + TAB_H / 2) + KERF / 2, TAB_W - KERF, TAB_H - KERF))
    text(px, 15, L.LEGEND[ref])

# the amp's name, upper left, inside the cabinet opening
el.append('<text x="%.3f" y="%.3f" class="lbl" text-anchor="start" '
          'style="font-size:7px;font-weight:bold;letter-spacing:1px">DISCRETE 15</text>' % (X(-142), Y(37)))

# parts on wires
px, pz = L.WIRED['SW1']
hole(px, pz, 6.5)
text(px, pz + 8, 'BRIGHT')
px, pz = L.WIRED['D2']
hole(px, pz, 6.9)
text(px, pz - 16, 'ON')
px, pz = L.WIRED['SW2']
hole(px, pz, 12.7)
text(px, 6, 'POWER')                # on the same line as the other legends; the switch sits 3 mm higher
px, pz = L.WIRED['F1']
d_hole(px, pz, 12.7, 12.0, 1)
text(px, pz - 16, 'FUSE')
text(px, pz - 21, 'T 3.15 A')
px, pz = L.WIRED['J7']
d_hole(px, pz, 10.9, 9.8, 1)        # Tensility 54-00402, M11 thread with one flat
text(px, pz - 16, '36 V DC')
text(px, pz - 21, 'CENTRE +')
px, pz = L.WIRED['H1']
hole(px, pz, 4.3)
text(px, pz - 16, 'EARTH')

# board support ribs: two tab slots and a screw hole each (see brackets.svg)
for name, board, px, depth, screws in L.RIBS:
    for v0, v1 in L.RIB_TABS:
        el.append('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f"/>' % (
            X(px - L.RIB_T / 2) + KERF / 2, Y(L.BOARD_Z - v0) + KERF / 2,
            L.RIB_T - KERF, (v1 - v0) - KERF))
    hole(px, L.BOARD_Z - L.RIB_SCREW, 3.2)
    text(px, L.BOARD_Z - L.RIB_TABS[1][1] - 5, 'rib ' + name, 3)

# reference only: cabinet opening and board edges
ref_rect(-L.CUTOUT_W / 2, -L.CUTOUT_H / 2, L.CUTOUT_W / 2, L.CUTOUT_H / 2)
top = -L.POT_AXIS
for px0, bw, name in ((L.PRE_PX0, L.PRE_W, 'preamp board'), (L.PA_PX0, L.PA_W, 'power amp board')):
    ref_rect(px0 - bw, top - 1.5, px0, top)
    text(px0 - bw / 2, top - 7, name + ' (edge on, component side up)', 3)
text(-70, -L.CUTOUT_H / 2 + 3, 'cabinet opening 296 x 92 (reference)', 3)

svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g">\n'
       '<style>path,rect,circle{fill:none;stroke:#ff0000;stroke-width:0.2}'
       '.ref{stroke:#0000ff;stroke-dasharray:2 1}'
       '.lbl{font-family:sans-serif;fill:#0000ff}</style>\n%s\n</svg>\n') % (
    w + 2 * MARGIN, h + 2 * MARGIN, w + 2 * MARGIN, h + 2 * MARGIN, '\n'.join(el))
import cutnote
svg = cutnote.stamp(svg, 'amp_panel.svg: Discrete 15 amp panel', cutnote.ACRYLIC,
                    ('Cut sizes allow for a %.3f mm kerf.' % KERF,))
open(OUT, 'w').write(svg)
print('wrote', OUT)

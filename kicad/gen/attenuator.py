"""Draw the speaker attenuator assembly (attenuator.svg in the repo root).

Run:  python3 attenuator.py
Three views: where it sits on the top strip of the cabinet's back frame
(seen from outside), the aluminium plate with the resistors, and the wiring.
Red strokes are holes or cuts at nominal size (no kerf allowance: the plate
is metal and the frame holes are drilled); blue is reference only.
Cabinet dimensions are read off cabinet.svg. Resistor body sizes are nominal
for 50 W and 25 W metal-clad parts and must be checked against the parts.
"""
import os

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'attenuator.svg'))

# ---- cabinet back frame, top strip (from cabinet.svg) -------------------
FRAME_X0, FRAME_Y0 = 375.033, 11.032    # cabinet.svg position of the strip's top-left corner
STRIP_W = 723.0 - 375.033 - 0.067       # interior width between the sides, 347.9
STRIP_H = 86.160 - 11.032               # under the top panel to the port's top edge, 75.1
PORT_X0, PORT_W = 395.159 - FRAME_X0, 307.681

# ---- assembly ------------------------------------------------------------
PLATE_W, PLATE_H, PLATE_T = 240.0, 62.0, 3.0
PLATE_X0 = 93.0                         # strip coordinates, outside view
PLATE_Y0 = (STRIP_H - PLATE_H) / 2
INSET = 6.0                             # plate screw holes from the plate edges
SPACER = 10.0                           # plate stands this far off the wood
SCREW_D, SWITCH_D = 4.3, 12.7
SWITCHES = [(28.0, 'S1', 'FULL / QUIET'), (63.0, 'S2', 'LOW / LOWER')]
SW_Y = STRIP_H / 2
# (name, value, centre x on the plate, body length, body width, length over terminals)
RES = [('Rp1', '3.3 ohm 25 W', 40.0, 28.0, 28.0, 51.0),
       ('Rs', '6.8 ohm 50 W', 120.0, 51.0, 30.0, 72.0),
       ('Rp2', '1.5 ohm 25 W', 200.0, 28.0, 28.0, 51.0)]

el = []


def rect(x, y, w, h, cls=''):
    el.append('<rect %sx="%.3f" y="%.3f" width="%.3f" height="%.3f"/>' % (
        'class="%s" ' % cls if cls else '', x, y, w, h))


def circle(x, y, d, cls=''):
    el.append('<circle %scx="%.3f" cy="%.3f" r="%.3f"/>' % (
        'class="%s" ' % cls if cls else '', x, y, d / 2))


def line(x1, y1, x2, y2, cls='ref'):
    el.append('<line class="%s" x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f"/>' % (cls, x1, y1, x2, y2))


def text(x, y, s, size=4, anchor='start'):
    el.append('<text x="%.3f" y="%.3f" class="lbl" text-anchor="%s" style="font-size:%gpx">%s</text>'
              % (x, y, anchor, size, s))


def plate_holes(ox, oy):
    return [(ox + x, oy + y) for x in (INSET, PLATE_W - INSET) for y in (INSET, PLATE_H - INSET)]


# ---- view 1: back frame top strip, outside view --------------------------
OX, OY = 15.0, 25.0
text(OX, OY - 12, 'BACK FRAME, TOP STRIP, SEEN FROM OUTSIDE (%.1f x %.1f mm under the top panel)'
     % (STRIP_W, STRIP_H), 5)
text(OX, OY - 5, 'In cabinet.svg: x = %.3f + x here, y = %.3f + y here (mirror x if that drawing '
     'is the inside face)' % (FRAME_X0, FRAME_Y0), 3.5)
rect(OX, OY, STRIP_W, STRIP_H, 'ref')
line(OX + PORT_X0, OY + STRIP_H, OX + PORT_X0 + PORT_W, OY + STRIP_H, 'port')
text(OX + STRIP_W / 2, OY + STRIP_H + 5, 'top edge of the open-back port', 3.5, 'middle')
rect(OX + PLATE_X0, OY + PLATE_Y0, PLATE_W, PLATE_H, 'ref')
text(OX + PLATE_X0 + PLATE_W / 2, OY + STRIP_H / 2 + 1.5,
     'aluminium plate inside, on %g mm spacers' % SPACER, 4, 'middle')
for x, y in plate_holes(OX + PLATE_X0, OY + PLATE_Y0):
    circle(x, y, SCREW_D)
for x, name, legend in SWITCHES:
    circle(OX + x, OY + SW_Y, SWITCH_D)
    text(OX + x, OY + SW_Y - 11, name, 4, 'middle')
    for i, word in enumerate(legend.split(' / ')):
        text(OX + x, OY + SW_Y + (-22 if i == 0 else 16), word, 3.5, 'middle')
text(OX, OY + STRIP_H + 12, 'Holes: 4 x %.1f mm (M4 plate screws) at x %s, y %.1f and %.1f; '
     '2 x %.1f mm (toggle switches) at x %s, y %.1f' % (
         SCREW_D, ' and '.join('%.1f' % (PLATE_X0 + v) for v in (INSET, PLATE_W - INSET)),
         PLATE_Y0 + INSET, PLATE_Y0 + PLATE_H - INSET, SWITCH_D,
         ' and '.join('%.1f' % s[0] for s in SWITCHES), SW_Y), 3.5)

# ---- view 2: the plate, component face -----------------------------------
PX, PY = 15.0 + PLATE_X0, 150.0
text(15, PY - 12, 'PLATE, %g x %g x %g mm ALUMINIUM, RESISTOR FACE (faces into the cabinet)'
     % (PLATE_W, PLATE_H, PLATE_T), 5)
text(15, PY - 5, 'Resistor outlines are nominal: mark and drill the M3 mounting holes from the '
     'parts. Use thermal compound.', 3.5)
rect(PX, PY, PLATE_W, PLATE_H)
for x, y in plate_holes(PX, PY):
    circle(x, y, SCREW_D)
for name, value, cx, bl, bw, tl in RES:
    cy = PY + PLATE_H / 2
    rect(PX + cx - bl / 2, cy - bw / 2, bl, bw, 'ref')
    line(PX + cx - tl / 2, cy, PX + cx - bl / 2, cy)
    line(PX + cx + bl / 2, cy, PX + cx + tl / 2, cy)
    text(PX + cx, cy - 1, name, 4, 'middle')
    text(PX + cx, cy + 4, value, 3, 'middle')

# ---- view 3: wiring --------------------------------------------------------
WX, WY = 15.0, 250.0
text(WX, WY - 10, 'WIRING (0.75 sq mm or 18 AWG wire)', 5)


def wire(*pts):
    for a, b in zip(pts, pts[1:]):
        line(WX + a[0], WY + a[1], WX + b[0], WY + b[1], 'wire')


def res(x, y, name, vertical=False):
    w, h = (8, 22) if vertical else (22, 8)
    rect(WX + x - w / 2, WY + y - h / 2, w, h, 'wire')
    text(WX + x + (7 if vertical else 0), WY + y + (1.5 if vertical else -6), name, 4,
         'start' if vertical else 'middle')


def dot(x, y):
    circle(WX + x, WY + y, 1.6, 'dot')


text(WX, WY + 11.5, 'AMP +  (J2 pin 1)', 4)
wire((40, 10), (60, 10))
dot(60, 10)
text(WX + 60, WY + 4, 'S1a common', 3.5, 'middle')
# FULL path
wire((60, 10), (72, 0), (190, 0), (202, 10))
text(WX + 131, WY - 3, 'FULL: straight through', 3.5, 'middle')
# QUIET path
wire((60, 10), (72, 20), (95, 20))
res(106, 20, 'Rs')
wire((117, 20), (190, 20), (202, 10))
text(WX + 131, WY + 32, 'QUIET: through Rs', 3.5, 'middle')
dot(202, 10)
text(WX + 202, WY + 4, 'S1b common', 3.5, 'middle')
wire((202, 10), (222, 10))
text(WX + 225, WY + 11.5, 'SPEAKER +', 4)
# shunts
dot(150, 20)
wire((150, 20), (150, 36))
res(150, 47, 'Rp1', True)
wire((150, 58), (150, 76))
dot(170, 20)
wire((170, 20), (170, 28))
dot(170, 28)
wire((170, 28), (175, 34))
text(WX + 178, WY + 31, 'S2 (closed = LOWER)', 3.5)
dot(170, 36)
res(170, 47, 'Rp2', True)
wire((170, 36), (170, 36))
wire((170, 58), (170, 76))
wire((40, 76), (222, 76))
dot(150, 76)
dot(170, 76)
text(WX, WY + 77.5, 'AMP -  (J2 pin 2)', 4)
text(WX + 225, WY + 77.5, 'SPEAKER -', 4)
notes = ['S1: DPDT on-on toggle, 5 A or more. S1a common to the amp, S1b common to the speaker; '
         'the two FULL contacts are joined to each other, the QUIET contacts go to the two ends of Rs.',
         'S2: SPST toggle, 5 A or more, in series with Rp2.',
         'QUIET with S2 open is about 12 dB down (15 W becomes about 1 W); with S2 closed about '
         '18.5 dB down (about 0.2 W).',
         'In FULL, S1 disconnects both ends of Rs, so nothing loads the amp but the speaker.']
for i, n in enumerate(notes):
    text(WX, WY + 92 + 6 * i, n, 3.5)

W, H = 15 + STRIP_W + 15, WY + 92 + 6 * len(notes) + 5
svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%.1fmm" height="%.1fmm" viewBox="0 0 %.1f %.1f">\n'
       '<style>rect,circle,path{fill:none;stroke:#ff0000;stroke-width:0.2}'
       '.ref{stroke:#0000ff;stroke-dasharray:1.5 1}.port{stroke:#0000ff;stroke-width:0.6}'
       '.wire{stroke:#0000ff;stroke-width:0.4;stroke-dasharray:none}'
       '.dot{fill:#0000ff;stroke:none}'
       '.lbl{font-family:sans-serif;fill:#0000ff}</style>\n%s\n</svg>\n' % (W, H, W, H, '\n'.join(el)))
open(OUT, 'w').write(svg)
print('wrote', OUT)
print('strip %.1f x %.1f mm; plate x %.1f to %.1f, y %.1f to %.1f; clear of the side walls by %.1f mm'
      % (STRIP_W, STRIP_H, PLATE_X0, PLATE_X0 + PLATE_W, PLATE_Y0, PLATE_Y0 + PLATE_H,
         STRIP_W - PLATE_X0 - PLATE_W))

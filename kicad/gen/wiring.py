"""Draw the amplifier's wiring diagram (docs/wiring.svg).

Run:  python3 wiring.py
A block diagram of everything that is joined by wires: guitar, the two
boards, the panel parts, the supply, the attenuator and the speaker.
Connector references and pin order follow build.py; change both together.
"""
import os

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'wiring.svg'))
SIG, PWR, GND, SPK, INK, MUTED = '#257de0', '#f47230', '#555555', '#00a383', '#1a1a1a', '#666666'
W, H = 1240, 800
el = []


def box(x, y, w, h, title, lines=(), fill='#ffffff', bold=True):
    el.append('<rect x="%g" y="%g" width="%g" height="%g" rx="6" fill="%s" stroke="%s" stroke-width="1.5"/>'
              % (x, y, w, h, fill, INK))
    text(x + w / 2, y + 20, title, size=14, weight='bold' if bold else 'normal')
    for i, t in enumerate(lines):
        text(x + w / 2, y + 40 + 16 * i, t, size=12, color=MUTED)


def region(x, y, w, h, label):
    el.append('<rect x="%g" y="%g" width="%g" height="%g" rx="10" fill="#f6f6f4" stroke="%s" '
              'stroke-width="1.2" stroke-dasharray="7 5"/>' % (x, y, w, h, MUTED))
    text(x + 12, y + 20, label, size=13, anchor='start', color=MUTED, weight='bold')


def text(x, y, s, size=12, anchor='middle', color=INK, weight='normal'):
    el.append('<text x="%g" y="%g" font-size="%g" text-anchor="%s" fill="%s" font-weight="%s">%s</text>'
              % (x, y, size, anchor, color, weight, s.replace('&', '&amp;')))


def wire(pts, color, arrow=False, width=2.5):
    d = 'M' + ' L'.join('%g %g' % p for p in pts)
    el.append('<path d="%s" fill="none" stroke="%s" stroke-width="%g" stroke-linejoin="round"%s/>'
              % (d, color, width, ' marker-end="url(#a%s)"' % color[1:] if arrow else ''))


def port(x, y, label, side):
    """A connector on a box edge; the label sits inside the box."""
    el.append('<rect x="%g" y="%g" width="12" height="22" fill="%s"/>' % (x - 6, y - 11, INK))
    dx, anchor = {'l': (12, 'start'), 'r': (-12, 'end')}[side]
    text(x + dx, y + 4, label, size=12, anchor=anchor, weight='bold')


def vport(x, y, label, below=True):
    el.append('<rect x="%g" y="%g" width="22" height="12" fill="%s"/>' % (x - 11, y - 6, INK))
    text(x, y + (22 if below else -12), label, size=12, weight='bold')


def pair(x0, x1, y, top, bottom, label, arrow_right=True, label_y=None):
    """Two parallel wires between x0 and x1, centred on y."""
    a, b = (x0, x1) if arrow_right else (x1, x0)
    wire([(a, y - 4), (b, y - 4)], top, arrow=True)
    wire([(a, y + 4), (b, y + 4)], bottom)
    text((x0 + x1) / 2, (label_y or y - 12), label, size=12)


# ---- regions --------------------------------------------------------------
region(170, 40, 610, 600, 'Amp panel (back of the cabinet, bottom opening)')
region(815, 110, 190, 260, 'Cabinet back frame, top')
region(1040, 110, 180, 260, 'Baffle')

# ---- boxes ----------------------------------------------------------------
box(20, 200, 110, 70, 'Guitar', ['single coil'])
box(200, 180, 210, 150, 'Preamp board', ['', '', '', 'Pots and input jack', 'are on the board'])
box(500, 180, 230, 150, 'Power amp board', ['', '', '', 'R39 for the light', 'is on the board'])
box(225, 80, 160, 50, 'SW1  BRIGHT', ['panel toggle'])
box(610, 80, 150, 50, 'D2  power light', ['panel LED'])
box(20, 470, 120, 70, '36 V 4 A adapter', ['5.5 x 2.5 mm plug,', 'centre positive'])
box(330, 430, 410, 180, 'Power entry (panel parts)', fill='#ffffff')
box(350, 465, 80, 50, 'J7', ['DC jack'], bold=True)
box(460, 465, 80, 50, 'F1', ['3.15 A T'], bold=True)
box(570, 465, 80, 50, 'SW2', ['POWER'], bold=True)
box(440, 552, 110, 50, 'H1', ['earth stud'], bold=True)
box(830, 180, 160, 150, 'Speaker attenuator',
    ['S1 FULL / QUIET', 'S2 LOW / LOWER', 'Rs, Rp1, Rp2 on an', 'aluminium plate', '(attenuator.svg)'])
box(1060, 180, 140, 150, 'Speaker', ['Celestion Eight 15', '8 ohm, 15 W'])

# ---- signal ---------------------------------------------------------------
wire([(130, 235), (194, 235)], SIG, arrow=True)
text(162, 225, 'cable', size=12)
port(200, 235, 'J1 input', 'l')
wire([(285, 130), (285, 180)], SIG)
wire([(325, 130), (325, 180)], SIG)
text(340, 160, '2 wires', size=12, anchor='start')
port(410, 215, 'J4', 'r')
port(500, 215, 'J6', 'l')
pair(416, 494, 215, SIG, GND, 'signal, ground')

# ---- power between the boards ---------------------------------------------
port(410, 295, 'J5', 'r')
port(500, 295, 'J8', 'l')
pair(416, 494, 295, PWR, GND, '+36 V, ground', arrow_right=False)

# ---- power light ----------------------------------------------------------
vport(690, 180, 'J11')
wire([(686, 174), (686, 130)], PWR, arrow=False)
wire([(694, 174), (694, 130)], GND)
text(704, 160, '2 wires', size=12, anchor='start')

# ---- power entry ----------------------------------------------------------
wire([(140, 496), (350, 496)], PWR, arrow=True)
wire([(140, 518), (300, 518), (300, 535), (390, 535), (390, 515)], GND)
text(240, 486, '+36 V (centre pin)', size=12)
text(215, 536, 'ground (sleeve)', size=12)
wire([(430, 490), (460, 490)], PWR)
wire([(540, 490), (570, 490)], PWR)
wire([(650, 490), (690, 490), (690, 342)], PWR, arrow=True)
wire([(390, 535), (710, 535), (710, 336)], GND)
wire([(495, 552), (495, 535)], GND)
vport(700, 330, 'J3', below=False)
text(722, 420, 'ground', size=12, anchor='start')
text(680, 420, '+36 V', size=12, anchor='end')

# ---- speaker --------------------------------------------------------------
port(730, 255, 'J2', 'r')
pair(736, 824, 255, SPK, SPK, '2 wires', label_y=240)
pair(990, 1054, 255, SPK, SPK, '', label_y=240)

# ---- legend and notes -----------------------------------------------------
y = 580
for color, label in ((SIG, 'Signal'), (PWR, '+36 V'), (GND, 'Ground'), (SPK, 'Speaker')):
    wire([(20, y), (60, y)], color)
    text(70, y + 4, label, size=12, anchor='start')
    y += 22
notes = [
    'Pin 1 of each two-way connector is signal or +36 V (speaker +, LED anode); pin 2 is the return.',
    'Neither speaker wire is ground: the return passes through R38 on the board. Do not ground it anywhere else.',
    'The panel is not metal, so the boards are grounded only through the wires shown.',
    'Run each pair of wires together. J4-J6 carries low-level signal: keep it short and away from the speaker wires.',
    'F1 is in the positive lead before SW2. D1 on the power amp board, in series after J3, blocks a reversed supply.',
]
for i, t in enumerate(notes):
    text(20, 690 + 20 * i, t, size=12, anchor='start', color=INK)

markers = ''.join('<marker id="a%s" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" '
                  'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="%s"/></marker>' % (c[1:], c)
                  for c in (SIG, PWR, GND, SPK))
svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
       'font-family="Helvetica, Arial, sans-serif">\n<defs>%s</defs>\n'
       '<rect width="%d" height="%d" fill="#ffffff"/>\n%s\n</svg>\n' % (W, H, W, H, markers, W, H, '\n'.join(el)))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w').write(svg)
print('wrote', OUT)

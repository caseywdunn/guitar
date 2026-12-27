"""Generate the amplifier schematics, one KiCad project per board
(kicad/preamp.kicad_sch and kicad/poweramp.kicad_sch).

Run from this directory:  python3 build.py
The circuit matches sim/preamp/preamp.cir and sim/poweramp/poweramp.cir; each part carries a
hidden SimRef field naming its element in those netlists, which check.py uses
to compare the two. Regenerating overwrites edits made in the KiCad GUI.
"""
import datetime
import json
import os
from schgen import Sheet, uid

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATE = '2026-12-25'
REV = 'A'

R, C, CP = 'Device:R', 'Device:C', 'Device:C_Polarized'
POT, TRIM = 'Device:R_Potentiometer', 'Device:R_Potentiometer_Trim'
JFET = 'Device:Q_NJFET_DSG'
D1_SYM, D1_VALUE = 'Diode:1N5822', 'SB560'      # the symbol is a generic axial Schottky



def sub(name, title):
    """One root sheet, and so one project and one board, per call."""
    s = Sheet(name, name, title, paper='A3')
    s.date = DATE
    s.rev = REV
    return s


class Numberer:
    """Hands out R1, C1, ... across the whole project."""
    def __init__(self):
        self.n = {}

    def __call__(self, prefix):
        self.n[prefix] = self.n.get(prefix, 0) + 1
        return '%s%d' % (prefix, self.n[prefix])


num = Numberer()


def two(sheet, lib, value, x, y, horiz=False, simref=None, flip=False, ref=None):
    """Place a two-terminal part; returns (part, first end, second end).

    Vertical: first end is the top. Horizontal: first end is the left.
    For polarised capacitors the first end is positive unless flip is set.
    """
    prefix = 'R' if lib == R else 'C'
    rot = 90 if horiz else 0
    if flip:
        rot += 180
    p = sheet.part(ref or num(prefix), lib, value, x, y, rot, simref=simref)
    a, b = p.pin(1), p.pin(2)
    if flip:
        a, b = b, a
    return p, a, b


TP = 'Connector:TestPoint'
JUMP, JUMP_OPEN = 'Jumper:Jumper_2_Bridged', 'Jumper:Jumper_2_Open'


def jumper(sheet, ref, value, x, y, vertical=False, fitted=True):
    """A two-pin header with a shunt; returns (part, first end, second end),
    first end left or top."""
    p = sheet.part(ref, JUMP if fitted else JUMP_OPEN, value, x, y, 90 if vertical else 0)
    a, b = sorted([p.pin(1), p.pin(2)])
    if not vertical:
        p.ref_at, p.val_at = (0, -2.4, None), (0, -1.5, None)
    return p, a, b



def testpoints(sheet, x0, y0, items, per_row=7, pitch=6):
    """A block of test point loops. items: (name, expected DC level, net),
    with an optional fourth entry giving the reference, for loops added
    later that must not renumber the ones after them.

    The net is a power symbol name (GND, +12V ...) or a net label that is
    also placed on the circuit node the loop belongs to.
    """
    for i, item in enumerate(items):
        name, level, net = item[:3]
        x, y = x0 + (i % per_row) * pitch, y0 + (i // per_row) * 7
        p = sheet.part(item[3] if len(item) > 3 else num('TP'), TP, name, x, y)
        p.ref_at, p.val_at = (0.6, -1.9, 'left'), (0.6, -1.0, 'left')
        p.level = level
        if net == 'GND':
            sheet.wire(p.pin(1), (x, y + 1))
            sheet.power(net, (x, y + 1))
        elif net.startswith('+') or net == 'VCC':
            sheet.wire(p.pin(1), (x, y + 1))
            sheet.power(net, (x, y + 1), rot=180)
        else:
            sheet.wire(p.pin(1), (x, y + 1), (x + 0.5, y + 1))
            sheet.label(net, (x + 0.5, y + 1))
            sheet.text(level, (x + 0.5, y + 1.9))


# =====================================================================
# Preamplifier
# =====================================================================
pre = sub('preamp', 'Preamplifier board')
s = pre
s.dy = 12
Y = 50

# input jack; the switched tip contact grounds the input with nothing plugged in
j = s.part('J1', 'Connector_Audio:AudioJack2_SwitchT', 'Input', 12, Y)
j.ref_at, j.val_at = (0, -3.2, None), (0, 4.4, None)
s.wire(j.pin('S'), (16, 49), (16, 53))
s.power('GND', (16, 53))
J1_TN = j.pin('TN')         # wired to the test input network, further down

# stage 1
_, a, b = two(s, R, '1M', 20, 53, simref='Rg1')
s.wire((20, Y), a)
s.power('GND', b)
_, a, b = two(s, R, '68k', 26, Y, horiz=True, simref='Rgs1')
s.wire(j.pin('T'), a)
q1 = s.part('Q1', JFET, 'J201', 33, Y, simref='J1')
s.wire(b, q1.pin(3))
_, a, b = two(s, R, '2.2k', 34, 56, simref='Rs1')
s.wire(q1.pin(2), a)
s.power('GND', b)
# drain load: 10 k and a 50 k trimmer in series (15 k for the modelled JFET),
# set for 8.3 V at the drain
_, a, b = two(s, R, '10k', 34, 43, simref='Rd1')
s.wire(b, q1.pin(1))
rv7 = s.part('RV7', TRIM, '50k', 34, 36.5)
rv7.val_at, rv7.ref_at = (-1.0, 0.9, 'right'), (-1.0, -0.1, 'right')
s.wire(rv7.pin(3), a)
s.wire(rv7.pin(1), (34, 32))
s.wire(rv7.pin(2), (37, 36.5), (37, 33), (34, 33))
s.power('+12V', (34, 32))
_, a, b = two(s, C, '22n', 40, 46, horiz=True, simref='C1')
s.wire((34, 46), a)

# gain pot and bright switch
# pots: pin 1 is the counterclockwise end, pin 3 the clockwise end. Gain,
# treble and master are drawn mirrored so pin 3 is the hot end and clockwise
# gives more (confirmed on the breadboard, builds/preamp-bb1.md)
rv1 = s.part('RV1', POT, '500k log', 46, Y, mirror='x', simref='Rpb,Rpa')
rv1.val_at, rv1.ref_at = (-1.0, 0.9, 'right'), (-1.0, -0.1, 'right')
_, ja, jb = jumper(s, 'JP7', 'Insert A', 43.5, 46)
s.wire(b, ja)
s.wire(jb, (46, 46), rv1.pin(3))
s.wire(rv1.pin(1), (46, 53))
s.power('GND', (46, 53))
s.text('GAIN', (41.5, 52.3))
_, a, b = two(s, C, '220p', 50, 42, horiz=True)
s.wire((46, 46), (46, 42), a)
sw = s.part('SW1', 'Switch:SW_SPST', 'Bright', 56, 42)
sw.ref_at, sw.val_at = (0, -1.6, None), (0, 1.3, None)
s.wire(b, sw.pin(1))
s.wire(sw.pin(2), (60, 42), (60, Y))

# stage 2
_, a, b = two(s, R, '47k', 64, Y, horiz=True, simref='Rgs2')
s.wire(rv1.pin(2), a)
q2 = s.part('Q2', JFET, 'J201', 71, Y, simref='J2')
s.wire(b, q2.pin(3))
_, a, b = two(s, R, '2.2k', 72, 56, simref='Rs2')
s.wire(q2.pin(2), a)
s.wire(b, (72, 58.5))
s.power('GND', (72, 58.5))
_, ca, cb = two(s, C, '1u', 77, 56, simref='Cs2')
s.wire((72, 53.5), (77, 53.5), ca)
# optional resistor in series with the bypass capacitor, to reduce stage 2's
# gain. Normally shorted by JP12, a solder jumper with a cuttable bridge.
r41, ra, rb = two(s, R, 'n.f.', 77, 61.5, ref='R41')
r41.dnp = True
s.wire(cb, ra)
s.wire(rb, (77, 64.5))
s.power('GND', (77, 64.5))
jp12 = s.part('JP12', 'Jumper:SolderJumper_2_Bridged', 'Cut for R41', 81, 61.5, 90)
ja, jb = sorted([jp12.pin(1), jp12.pin(2)], key=lambda q: q[1])
jp12.ref_at, jp12.val_at = (1.2, -0.4, 'left'), (1.2, 0.6, 'left')
s.wire(ja, (81, 58.5), (77, 58.5))
s.wire(jb, (81, 64.5), (77, 64.5))
# drain load: 10 k and a 50 k trimmer in series (22 k for the modelled JFET),
# set for 6.6 V at the drain
_, a, b = two(s, R, '10k', 72, 43, simref='Rd2')
s.wire(b, q2.pin(1))
rv8 = s.part('RV8', TRIM, '50k', 72, 36.5)
rv8.val_at, rv8.ref_at = (-1.0, 0.9, 'right'), (-1.0, -0.1, 'right')
s.wire(rv8.pin(3), a)
s.wire(rv8.pin(1), (72, 32))
s.wire(rv8.pin(2), (75, 36.5), (75, 33), (72, 33))
s.power('+12V', (72, 32))
_, a, b = two(s, C, '22n', 78, 46, horiz=True, simref='C2')
s.wire((72, 46), a)

# tone stack
TS = (84, 46)
_, ja, jb = jumper(s, 'JP4', 'Insert B', 81.5, 46)
s.wire(b, ja)
s.wire(jb, TS)
_, a, b = two(s, C, '470p', 89, 40, horiz=True, simref='Ct')
s.wire(TS, (84, 40), a)
rv2 = s.part('RV2', POT, '100k log', 95, 45, mirror='x', simref='Rtl,Rtu')
rv2.val_at, rv2.ref_at = (-1.0, 0.9, 'right'), (-1.0, -0.1, 'right')
s.wire(b, (95, 40), rv2.pin(3))
s.text('TREBLE', (89.3, 47.5))
_, a, b = two(s, R, '100k', 84, 50, simref='Rslope')
s.wire(TS, a)
TJ = (84, 53)
s.wire(b, TJ)
_, a, b = two(s, C, '100n', 89, 53, horiz=True, simref='Cb')
s.wire(TJ, a)
rv3 = s.part('RV3', POT, '100k log', 95, 57, simref='Rbass')
rv3.val_at, rv3.ref_at = (-1.0, 0.9, 'right'), (-1.0, -0.1, 'right')
s.wire(b, (95, 53))
s.wire(rv2.pin(1), rv3.pin(1))
s.text('BASS', (90.3, 59.2))
TM = (95, 60)
s.wire(rv3.pin(3), TM)
s.wire(rv3.pin(2), (98, 57), (98, 60), TM)
_, a, b = two(s, C, '47n', 89, 61.5, horiz=True, simref='Cm')
s.wire(TJ, (84, 61.5), a)
s.wire(b, (95, 61.5))
_, a, b = two(s, R, '6.8k', 95, 64.5, simref='Rmid')
s.wire(TM, a)
s.power('GND', b)

# recovery: Q3 follower
_, a, b = two(s, C, '22n', 103, 45, horiz=True, simref='C3')
_, ja, jb = jumper(s, 'JP8', 'Insert C', 99.5, 45)
s.wire(rv2.pin(2), ja)
s.wire(jb, a)
q3 = s.part('Q3', 'Transistor_BJT:2N3904', '2N3904', 113, 45, simref='Q3')
s.wire(b, q3.pin(2))
_, a, b = two(s, R, '220k', 108, 41, simref='Rbb')
s.wire(b, (108, 45))
M3 = (103, 32)
_, da, db = two(s, R, '100k', 103, 29, simref='Rda')
s.wire(da, (103, 26))
s.power('+24V', (103, 26))
_, ea, eb = two(s, R, '100k', 103, 35, simref='Rdb')
s.wire(db, ea)
s.power('GND', eb)
s.wire(M3, (108, 32), a)
_, a, b = two(s, CP, '10u', 120, 39, simref='Cbs')
s.wire((108, 32), (120, 32), a)
E3 = (114, 49)
s.wire(b, (120, 49), (119.5, 49))
s.wire((119.5, 49), E3)
s.wire(q3.pin(3), (114, 36))
s.power('+24V', (114, 36))
_, a, b = two(s, R, '10k', 114, 53, simref='Re3')
s.wire(q3.pin(1), a)
s.power('GND', b)

# recovery: Q4 gain stage
_, a, b = two(s, C, '1u', 125, 49, horiz=True, simref='C4')
jumper(s, 'JP9', 'Insert D', 121.5, 49)    # its ends land on the wire's end and on C4
q4 = s.part('Q4', 'Transistor_BJT:2N3904', '2N3904', 136, 49, simref='Q4')
s.wire(b, q4.pin(2))
_, a, b = two(s, R, '220k', 131, 43, simref='Rb4a')
s.wire(b, (131, 49))
s.wire(a, (131, 39))
s.power('+24V', (131, 39))
_, a, b = two(s, R, '30k', 131, 54, simref='Rb4b')
s.wire((131, 49), a)
s.power('GND', b)
_, a, b = two(s, R, '10k', 137, 42, simref='Rc4')
s.wire(b, q4.pin(3))
s.wire(a, (137, 39))
s.power('+24V', (137, 39))
_, a, b = two(s, R, '1.5k', 137, 55, simref='Re4a')
s.wire(q4.pin(1), a)
_, ra, rb = two(s, R, '680', 137, 61, simref='Re4b')
s.wire(b, ra)
_, ca, cb = two(s, CP, '22u', 142, 61, simref='Ce4')
s.wire((137, 58), (142, 58), ca)
s.wire(rb, (137, 63.5))
s.wire(cb, (142, 63.5), (137, 63.5))
s.power('GND', (137, 63.5))
_, a, b = two(s, C, '1u', 144, 45, horiz=True, simref='C5')
s.wire((137, 45), a)

# master volume
rv4 = s.part('RV4', POT, '100k log', 150, 49, mirror='x', simref='Rmb,Rma')
rv4.val_at, rv4.ref_at = (-1.0, 0.9, 'right'), (-1.0, -0.1, 'right')
_, ja, jb = jumper(s, 'JP3', 'Insert E', 148, 45)
s.wire(b, ja)
s.wire(jb, (150, 45), rv4.pin(3))
s.wire(rv4.pin(1), (150, 52))
s.power('GND', (150, 52))
s.text('MASTER', (144.2, 51.4))
j = s.part('J4', 'Connector_Generic:Conn_01x02', 'To power amp', 158, 49)
j.ref_at, j.val_at = (0.4, -1.6, None), (0.4, 2.6, None)
s.wire(rv4.pin(2), j.pin(1))
s.wire(j.pin(2), (155, 50), (155, 53))
s.power('GND', (155, 53))

# test points: labels on the circuit nodes, loops in a block below
s.label('IN', (20, Y))
s.label('GAIN_W', (52, Y))
s.label('TONE', (97, 45))
s.label('Q3_E', (115, 49))
s.label('Q4_C', (138, 45))
s.label('Q4_E', q4.pin(1), rot=180, justify='right bottom')
s.label('OUT', (152, 49))
testpoints(s, 110, 71, [
    ('IN', '0 V', 'IN'), ('Q1 D', '8.3 V', 'Q1_D'), ('GAIN W', '0 V', 'GAIN_W'),
    ('Q2 D', '6.6 V', 'Q2_D'), ('TONE', '0 V', 'TONE'), ('Q3 E', '9.6 V', 'Q3_E'),
    ('Q4 C', '14.6 V', 'Q4_C'), ('OUT', '0 V', 'OUT'), ('+36V', '36 V', '+36V'),
    ('+24V', '24 V', '+24V'), ('+12V', '12 V', '+12V'), ('GND', '0 V', 'GND'),
    ('GND', '0 V', 'GND'), ('GND', '0 V', 'GND'),
    # sources and Q4's emitter: with the rail and the drain these give each
    # stage's current and the drain trimmer's value without lifting a part
    ('Q1 S', '0.28 V', 'Q1_S', 'TP28'), ('Q2 S', '0.28 V', 'Q2_S', 'TP29'),
    ('Q4 E', '2.1 V', 'Q4_E', 'TP30')])
s.text('Test points', (108, 65), 1.8)

# section headings carry the names of the boxes on the board's top silkscreen (layout.py)
s.text('STAGE 1  (clean, 4.4x)', (16, 36), 1.8)
s.text('STAGE 2  (overdrive, 17x)', (52, 36), 1.8)
s.text('TONE STACK  (Fender two-knob)', (84, 36), 1.8)
s.text('FOLLOWER', (106, 28), 1.8)
s.text('GAIN STAGE  (recovery)', (128, 34), 1.8)
s.text('SUPPLY', (14, 84), 1.8)
s.text('JFET stages on +12 V, recovery stage on +24 V. Values and bias targets: PLAN.md.\n'
       'Simulation netlist: sim/preamp/preamp.cir (15 k and 22 k drain loads). Set RV7 for\n'
       '8.3 V at TP2 and RV8 for 6.6 V at TP4 (clockwise raises the voltage); each drain\n'
       'load adjusts from 10 k to 60 k. Stage current = source voltage (TP28, TP29) / 2.2 k.\n'
       'RV1 to RV4 and J1 are right-angle board-mount parts along the panel edge; the\n'
       'board hangs from the panel by their nuts. SW1 is on the panel, on two wires.\n'
       'JP1 connects a 56k load in place of the power amp input: fit its shunt only when\n'
       'the power amp is not connected.\n'
       'JP7, JP4, JP8, JP9 and JP3 are insert points A to E: shunt fitted for normal use, or removed\n'
       'with an add-on circuit wired across the two pins. JP9 carries 9.6 V DC. J10 powers add-ons (10 mA at most\n'
       'from the 24 V and 12 V pins together). Its 12 V pin is the regulator output, ahead of R20, so that an\n'
       'add-on does not pull down the filtered +12 V rail of the JFET stages.',
       (12, 78.5))

# supply: +36 V from the power amp board, regulated to +24 V and +12 V
PY, GY = 90, 96
j = s.part('J5', 'Connector_Generic:Conn_01x02', 'Power 36 V', 14, PY, rot=180)
j.ref_at, j.val_at = (0, -3.0, None), (0, 2.6, None)
s.wire(j.pin(1), (22.5, PY))
s.wire((20, PY), (20, 88))
s.power('+36V', (20, 88))
s.power('PWR_FLAG', (18, PY))
s.wire(j.pin(2), (17, 89), (17, GY), (67, GY))
s.power('GND', (23, GY))
s.power('PWR_FLAG', (20, GY), rot=180)
_, a, b = two(s, R, '220', 24, PY, horiz=True)
_, ca, cb = two(s, CP, '100u', 29, 93)
s.wire(b, (33, PY))
s.label('U1_IN', (26, PY))
s.wire((29, PY), ca)
s.wire(cb, (29, GY))
s.power('PWR_FLAG', (31, PY))
u = s.part('U1', 'Regulator_Linear:L78L24_TO92', '78L24', 36, PY)
u.ref_at, u.val_at = (0, -2.9, None), (0, -1.9, None)
s.wire(u.pin(2), (36, GY))
s.wire(u.pin(1), (47, PY))
_, ca, cb = two(s, CP, '10u', 43, 93)
s.wire((43, 88), (43, PY))
s.wire((43, PY), ca)
s.power('+24V', (43, 88))
s.wire(cb, (43, GY))
u = s.part('U2', 'Regulator_Linear:L78L12_TO92', '78L12', 50, PY)
u.ref_at, u.val_at = (0, -2.9, None), (0, -1.9, None)
s.wire(u.pin(2), (50, GY))
_, ca, cb = two(s, CP, '10u', 57, 93)
s.wire(u.pin(1), (60.5, PY))
s.label('12V_AUX', (53.5, PY))
s.wire((57, PY), ca)
s.wire(cb, (57, GY))
_, a, b = two(s, R, '220', 62, PY, horiz=True)
_, ca, cb = two(s, CP, '100u', 67, 93)
s.wire(b, (67, PY), ca)
s.wire((67, PY), (67, 88))
s.power('+12V', (67, 88))
s.wire((67, PY), (70, PY), (70, 89))
s.power('PWR_FLAG', (70, 89))
s.wire(cb, (67, GY))
j = s.part('J10', 'Connector_Generic:Conn_01x04', 'Aux power', 83, 89)
j.ref_at, j.val_at = (0.4, -1.6, None), (0.4, 4.6, None)
for n, (rail, x) in enumerate((('+36V', 79), ('+24V', 77), ('12V_AUX', 76), ('GND', 79)), 1):
    px, py = j.pin(n)
    s.wire((px, py), (x, py))
    if rail == '12V_AUX':       # the regulator's output, ahead of R20: see the note above
        s.label(rail, (x, py))
    else:
        s.power(rail, (x, py))
# 100 nF close to each regulator pin (ST's data sheet asks for 0.33 uF in and 0.1 uF out;
# the electrolytics are further away). Explicit references: added after the rest was numbered.
for ref, rail, x in (('C29', 'U1_IN', 58), ('C30', '+24V', 66), ('C31', '12V_AUX', 74)):
    _, ca, cb = two(s, C, '100n', x, 76, ref=ref)
    s.wire(ca, (x, 73.5))
    if rail.startswith('+'):
        s.power(rail, (x, 73.5))
    else:
        s.label(rail, (x, 73.5))
    s.power('GND', cb)
s.text('Regulator bypass, at the pins: C29 U1 in, C30 U1 out and U2 in, C31 U2 out', (56, 70.5))
# a ground pin beside each insert point, for the add-on circuit's ground
for n, (ref, x) in enumerate((('J12', 24), ('J13', 34), ('J14', 44), ('J15', 54), ('J16', 64))):
    j = s.part(ref, 'Connector_Generic:Conn_01x01', 'GND', x, 22)
    j.ref_at, j.val_at = (0.4, -1.6, None), (0.4, 1.6, None)
    px, py = j.pin(1)
    s.wire((px, py), (px - 2, py), (px - 2, py + 2))
    s.power('GND', (px - 2, py + 2))
s.text('Insert grounds: J14 is beside JP7 (insert A), J12 beside JP4 (B), J15 beside JP8 (C),\n'
       'J16 beside JP9 (D), J13 beside JP3 (E)', (12, 17))

# the JFETs that are fitted: surface-mount, on the bottom of the board and
# joined to the through-hole positions by net labels. The through-hole
# positions stay as the alternate: fit one or the other
for alt, orig, x in (('Q12', q1, 91), ('Q13', q2, 101)):
    for n, tag in ((1, 'D'), (2, 'S'), (3, 'G')):
        s.label('%s_%s' % (orig.ref, tag), orig.pin(n))
    a = s.part(alt, JFET, 'MMBFJ201', x, PY)
    orig.dnp = True
    d, sp, g = a.pin(1), a.pin(2), a.pin(3)
    s.wire(d, (d[0], d[1] - 2))
    s.label('%s_D' % orig.ref, (d[0], d[1] - 2))
    s.wire(sp, (sp[0], sp[1] + 2))
    s.label('%s_S' % orig.ref, (sp[0], sp[1] + 2))
    s.wire(g, (g[0] - 2, g[1]))
    s.label('%s_G' % orig.ref, (g[0] - 2, g[1]), rot=180, justify='right bottom')
s.text('STAGE 1 and STAGE 2: JFETs as fitted (SMD)', (84, 84), 1.8)
s.text('Q12 and Q13 (SOT-23, bottom side) are fitted. They are wired in parallel with the\n'
       'TO-92 positions Q1 and Q2, which stay empty. Never fit both.', (84, 98))

# =====================================================================
# Power amplifier
# =====================================================================
pa = sub('poweramp', 'Power amplifier board')
s = pa
s.dy = 8
Y = 50

j = s.part('J6', 'Connector_Generic:Conn_01x02', 'From preamp', 6, Y, rot=180)
j.ref_at, j.val_at = (0, -3.0, None), (0, 2.6, None)
_, a, b = two(s, C, '1u', 19.5, Y, horiz=True, simref='Cin')
# rework position: series link and unfitted shunt, an RF filter if one is needed
_, ra, rb = two(s, R, 'link', 12.5, Y, horiz=True, ref='R40')
s.wire(j.pin(1), ra)
_, ja, jb = jumper(s, 'JP10', 'Insert F', 16, Y)
assert ja == rb and jb == a, (ja, rb, jb, a)
c27, ca, cb = two(s, C, 'n.f.', 14, 53, ref='C27')
c27.dnp = True
s.wire((14, Y), ca)
s.power('GND', cb)
s.wire(j.pin(2), (10, 49), (10, 53))
s.power('GND', (10, 53))

# input bias
s.power('VCC', (24, 22))
_, a, b2 = two(s, R, '10k', 24, 25, simref='Rfil')
s.wire((24, 22), a)
_, ca, cb = two(s, CP, '100u', 18, 32, simref='Cfil')
s.wire((24, 28), (18, 28), ca)
s.power('GND', cb)
_, a, r1b = two(s, R, '110k', 24, 31.5, simref='Rb1')
s.wire(b2, a)
rv5 = s.part('RV5', TRIM, '50k', 24, 37)
rv5.val_at, rv5.ref_at = (-1.0, 0.9, 'right'), (-1.0, -0.1, 'right')
s.wire(r1b, rv5.pin(1))
s.wire(rv5.pin(3), (24, Y))
s.wire(rv5.pin(2), (27, 37), (27, 40), (24, 40))
s.text('MIDPOINT', (15.5, 39.6))
_, a, bb_ = two(s, R, '100k', 24, 56, simref='Rb2')
s.wire((24, Y), a)
s.power('GND', bb_)

# Q5 input transistor (PNP, emitter up)
q5 = s.part('Q5', 'Transistor_BJT:2N3906', '2N3906', 32, Y, mirror='x', simref='Q1')
s.wire(b, q5.pin(2))
E1 = (33, 40)
s.wire(q5.pin(1), E1)
# Reverse base-emitter clamp. With the preamp overdriven and the master full the base is
# driven up to 8 V above the emitter, past the 2N3906's 5 V rating (tools/check_overdrive.py);
# the diode holds it to 0.6 V.
d3 = s.part('D3', 'Diode:1N4148', '1N4148', 29, 45, rot=270, simref='Dbe')
d3.ref_at, d3.val_at = (-1.1, -0.5, 'right'), (-1.1, 0.5, 'right')
s.wire(d3.pin(2), (29, Y))
s.wire(d3.pin(1), (29, 42), (33, 42))
_, a, b = two(s, R, '220', 37.5, 40, horiz=True, simref='Rg')
s.wire(E1, a)
jp, ja, jb = jumper(s, 'JP11', 'Insert G', 42, 42, vertical=True)
jp.ref_at, jp.val_at = (2.6, -0.9, 'left'), (2.6, 0.0, 'left')
s.wire(b, ja)
_, ca, cb = two(s, CP, '220u', 42, 45.5, simref='Cg')
assert jb == ca, (jb, ca)
jp, ja, jb = jumper(s, 'JP5', 'FB gnd', 42, 49, vertical=True)
jp.ref_at, jp.val_at = (2.6, -0.9, 'left'), (2.6, 0.0, 'left')
assert ja == cb, (ja, cb)
s.power('GND', jb)
jp, ja, jb = jumper(s, 'JP6', 'FB current', 40, 47, fitted=False)
jp.ref_at, jp.val_at = (-0.8, 1.2, 'right'), (-0.8, 2.1, 'right')
assert jb == cb, (jb, cb)
s.label('SPK_RTN', ja, rot=180, justify='right bottom')
_, a, b = two(s, R, '1.2k', 33, 64, simref='Rc1')
s.wire(q5.pin(3), a)
s.power('GND', b)

# Q6 voltage amplifier
q6 = s.part('Q6', 'Transistor_BJT:BD139', 'BD139', 54, 60, simref='Q2')
s.wire((33, 60), q6.pin(3))
s.wire(q6.pin(1), (55, 64))
s.power('GND', (55, 64))
_, a, b = two(s, C, '100p', 48, 57, simref='Cdom')
s.wire(b, (48, 60))
s.wire(a, (48, 54.5), (55, 54.5))

# Q7 bias spreader
q7 = s.part('Q7', 'Transistor_BJT:BD139', 'BD139', 54, 42, simref='Q3')
q7.ref_at, q7.val_at = (2.1, -0.5, 'left'), (2.1, 0.5, 'left')
s.wire(q7.pin(1), q6.pin(2))
B3 = (50, 42)
s.wire(q7.pin(3), B3)
_, a, b = two(s, R, '2.2k', 50, 38.5, simref='Rsp1')
b_ = b
s.wire(b_, B3)
BT = (55, 36)
s.wire(a, (50, 36), BT)
s.wire(q7.pin(2), BT)
# 620 ohm and a 500 ohm trimmer: wide enough for the spreader and the output
# devices to be off the models in opposite directions (builds/, PLAN.md)
_, a, b = two(s, R, '620', 50, 45, simref='Rsp2')
s.wire(B3, a)
rv6 = s.part('RV6', TRIM, '500', 50, 50)
rv6.val_at, rv6.ref_at = (-1.0, 0.9, 'right'), (-1.0, -0.1, 'right')
s.wire(b, rv6.pin(1))
s.wire(rv6.pin(3), (50, 52.5), (55, 52.5))
s.wire(rv6.pin(2), (52.5, 50), (52.5, 52.5))
s.text('BIAS', (44.6, 52.6))
_, a, b = two(s, CP, '10u', 60, 42, simref='Csp')
s.wire(BT, (60, 36), a)
s.wire(b, (60, 47.5), (55, 47.5))

# bootstrapped load
_, a, b = two(s, R, '1.5k', 55, 25.5, simref='Rbs1')
s.wire(a, (55, 22))
s.power('VCC', (55, 22))
_, a2, b2 = two(s, R, '1.5k', 55, 32, simref='Rbs2')
s.wire(b, a2)
s.wire(b2, BT)
_, a, b = two(s, CP, '100u', 64, 29, horiz=True, simref='Cbs')
s.wire((55, 29), a)
MID = (87, Y)
s.wire(b, (93, 29), (93, Y))

# drivers
q8 = s.part('Q8', 'Transistor_BJT:BD139', 'BD139', 72, 36, simref='Q4')
s.wire((60, 36), q8.pin(3))
s.wire(q8.pin(2), (73, 32))
s.power('VCC', (73, 32))
q9 = s.part('Q9', 'Transistor_BJT:BD140', 'BD140', 72, 64, mirror='x', simref='Q5')
s.wire((60, 47.5), (66, 47.5), (66, 64), q9.pin(3))
s.wire(q9.pin(2), (73, 68))
s.power('GND', (73, 68))
_, a, b = two(s, R, '220', 78, Y, simref='Rdrv')
s.wire(a, (78, 40))
s.wire(b, (78, 60))

# outputs
q10 = s.part('Q10', 'Transistor_BJT:TIP41C', 'TIP41C', 86, 40, simref='Q6')
s.wire(q8.pin(1), (73, 40), q10.pin(1))
s.wire(q10.pin(2), (87, 36))
s.power('VCC', (87, 36))
# local supply bypass: the reservoir is 120 mm of track away
_, ca, cb = two(s, C, '100n', 90, 37.5, ref='C28')
s.wire((87, 36), ca)
s.power('GND', cb)
q11 = s.part('Q11', 'Transistor_BJT:TIP42C', 'TIP42C', 86, 60, mirror='x', simref='Q7')
s.wire(q9.pin(1), (73, 60), q11.pin(1))
s.wire(q11.pin(2), (87, 64))
s.power('GND', (87, 64))
_, a, b = two(s, R, '0.33 2W', 87, 45.5, simref='Re6')
s.wire(q10.pin(3), a)
_, a2, b2 = two(s, R, '0.33 2W', 87, 54.5, simref='Re7')
s.wire(b, a2)
s.wire(b2, q11.pin(3))

# feedback
_, a, b = two(s, R, '4.7k', 65, 14, horiz=True, simref='Rfb')
s.wire(E1, (33, 14), a)
s.wire(b, (97, 14), (97, Y))

# Zobel, output capacitor, speaker
_, a, b = two(s, R, '10 1W', 101, 54, simref='Rz')
s.wire((101, Y), a)
_, a2, b2 = two(s, C, '100n', 101, 59, simref='Cz')
s.wire(b, a2)
s.power('GND', b2)
_, a, b = two(s, CP, '2200u 50V', 107, Y, horiz=True, simref='Cout')
s.wire(MID, a)
j2 = s.part('J2', 'Connector_Generic:Conn_01x02', 'Speaker 8R', 119, Y)
j2.ref_at, j2.val_at = (0.4, -1.6, None), (0.4, 2.6, None)
s.wire(b, j2.pin(1))
_, a, b = two(s, R, 'link', 115, 54, ref='R38')
s.wire(j2.pin(2), (115, 51), a)
s.power('GND', b)
s.label('SPK_RTN', (115, 52), rot=180, justify='right bottom')

# test points
s.label('IN', (10.5, Y))
s.label('Q5_B', (26, Y))
s.label('Q6_B', q6.pin(3), rot=180, justify='right bottom')
s.label('BIAS_T', (63, 36))
s.label('BIAS_B', (61, 47.5))
s.label('Q10_E', (87, 43))
s.label('MID', (88, Y))
s.label('Q11_E', (87, 57))
s.label('SPK', (110, Y))
testpoints(s, 112, 66, [
    ('IN', '0 V', 'IN'), ('Q5 B', '15 V', 'Q5_B'), ('BIAS T', 'MID + 1.3 V', 'BIAS_T'),
    ('BIAS B', 'MID - 1.3 V', 'BIAS_B'), ('Q10 E', 'MID + 8 mV', 'Q10_E'),
    ('MID', '18 V', 'MID'), ('Q11 E', 'MID - 8 mV', 'Q11_E'), ('SPK', '0 V', 'SPK'),
    ('+36V', '36 V', '+36V'), ('GND', '0 V', 'GND'), ('GND', '0 V', 'GND'),
    ('GND', '0 V', 'GND'), ('VCC', '36 V', 'VCC'),
    # Q6's base is Q5's collector: this voltage over 1.2 k is Q5's current
    ('Q6 B', '0.65 V', 'Q6_B', 'TP31')])
s.text('Test points', (110, 60), 1.8)

# section headings carry the names of the boxes on the board's top silkscreen (layout.py)
s.text('INPUT STAGE  (with half-rail bias)', (12, 18), 1.8)
s.text('VOLTAGE AMP  (with bias)', (42, 18), 1.8)
s.text('OUTPUT STAGE  (drivers and outputs)', (70, 26), 1.8)
s.text('On the board Q8 and Q9 are in VOLTAGE AMP,\nand Q7 is in OUTPUT STAGE (on the heatsink).', (70, 24))
s.text('SPEAKER OUTPUT', (101.5, 46.7), 1.8)
s.text('EMITTER\nRESISTORS', (94, 59.5), 1.8)
s.text('SAG RESISTOR', (110, 6.7), 1.8)
s.text('Insert points: shunt fitted for normal use. JP10 (insert F, ground J17) is the input.\n'
       'JP11 (insert G, ground J18) is in the feedback leg to ground: open, the gain falls to 1.\n'
       'Q7 mounts on the output heatsink with Q10 and Q11.\n'
       'Set RV6 to maximum resistance (lowest bias) before first power-up: fully clockwise,\n'
       'and check with a meter before soldering it in (pin 1 to pin 2 reads the full value).\n'
       'Then turn it anticlockwise for 8 to 10 mV across R (0.33 ohm), about 25 to 30 mA;\n'
       'a quarter turn is about 4 mA. Set RV5 for half rail at the output midpoint\n'
       '(clockwise lowers it). Simulation netlist: sim/poweramp/poweramp.cir.\n'
       'C20 (100 pF) goes in sockets so it can be changed if the amp rings.\n'
       'Optional current feedback: 0.33 ohm in the speaker return, and the bottom of the\n'
       '220 uF feedback capacitor moved from ground to the top of that resistor:\n'
       'fit 0.33 ohm 2 W as R38 (a wire link otherwise) and move the shunt from JP5 to JP6.',
       (12, 80))      # the anchor is the bottom of the last line

# power entry: panel jack, fuse and switch, then the board terminal
PY = 29
jk = s.part('J7', 'Connector:Barrel_Jack', 'DC in 36 V', 112, 30)
jk.ref_at, jk.val_at = (0, -3.0, None), (0, 3.2, None)
jk.on_board = False
f1 = s.part('F1', 'Device:Fuse', '3.15 A T', 119, PY, rot=90)
f1.ref_at, f1.val_at = (0, -1.3, None), (0, 1.5, None)
f1.on_board = False
s.wire(jk.pin(1), f1.pin(1))
sw = s.part('SW2', 'Switch:SW_SPST', 'Power', 125, PY)
sw.ref_at, sw.val_at = (0, -1.6, None), (0, 1.3, None)
sw.on_board = False
s.wire(f1.pin(2), sw.pin(1))
j = s.part('J3', 'Connector_Generic:Conn_01x02', 'Power in', 138, PY)
j.ref_at, j.val_at = (0.4, -1.6, None), (0.4, 2.6, None)
s.wire(sw.pin(2), j.pin(1))
s.label('DC_IN', (132, PY))
# D1 in series: a reversed supply is blocked, whatever the adapter's current limit.
# (As a shunt it relied on a 4 A adapter blowing a 3.15 A slow fuse.) Schottky, about 0.5 V.
d1 = s.part('D1', D1_SYM, D1_VALUE, 131, 25.5, rot=270)
d1.ref_at, d1.val_at = (1.1, -0.5, 'left'), (1.1, 0.5, 'left')
s.wire((131, PY), d1.pin(2))
s.wire(d1.pin(1), (131, 23))
s.power('+36V', (131, 23))
s.wire((131, 24), (134, 24))
s.power('PWR_FLAG', (134, 24))
GR = 36
s.wire(jk.pin(2), (116, 31), (116, GR), (142, GR))
s.wire(j.pin(2), (134, 30), (134, GR))
s.power('GND', (124, GR))
s.power('PWR_FLAG', (120, GR), rot=180)
h = s.part('H1', 'Mechanical:MountingHole_Pad', 'Earth stud M4', 142, 35)
h.ref_at, h.val_at = (1.2, -1.2, 'left'), (1.2, -0.2, 'left')
h.on_board = False
j = s.part('J8', 'Connector_Generic:Conn_01x02', 'To preamp 36 V', 156, 30)
j.ref_at, j.val_at = (0.4, -1.6, None), (0.4, 2.6, None)
s.wire(j.pin(1), (152, 30), (152, 26))
s.power('+36V', (152, 26))
s.wire(j.pin(2), (152, 31), (152, 33))
s.power('GND', (152, 33))
s.text('SUPPLY  (power entry)', (110, 22), 1.8)

# supply sag: series resistor and reservoir between +36V and the amplifier rail
s.power('+36V', (112, 12))
_, a, b = two(s, R, '10 10W', 118, 14, horiz=True, ref='R37')
s.wire((112, 12), (112, 14), a)
s.wire(b, (126, 14), (126, 12))
s.power('VCC', (126, 12))
s.power('PWR_FLAG', (124, 14))
_, ca, cb = two(s, CP, '4700u 50V', 126, 17, ref='C26')
s.wire((126, 14), ca)
s.power('GND', cb)
_, ja, jb = jumper(s, 'JP2', 'Sag off', 118, 10)
s.wire((114, 14), (114, 10), ja)
s.wire(jb, (122, 10), (122, 14))
s.text('Supply sag: remove the shunt on JP2 for sag,\nfit it for a stiff supply. R37 runs hot;\nstand it off the board.\nC26 is in the SUPPLY box on the board.', (130, 13))
s.text('J7, F1, SW2 and H1 are on the panel and wired to J3.\n'
       'D1 is in series with the supply: it blocks a reversed supply and drops about 0.5 V.', (110, 40))

# a ground pin beside each insert point
for ref, y in (('J17', 60), ('J18', 65)):
    j = s.part(ref, 'Connector_Generic:Conn_01x01', 'GND', 17, y)
    j.ref_at, j.val_at = (0.4, -1.6, None), (0.4, 1.6, None)
    px, py = j.pin(1)
    s.wire((px, py), (px - 2, py), (px - 2, py + 2))
    s.power('GND', (px - 2, py + 2))

# power light: the resistor is on the board, the LED is on the panel on two wires
s.power('+36V', (112, 80))
_, a, b = two(s, R, '15k', 118, 82, horiz=True, ref='R39')
s.wire((112, 80), (112, 82), a)
j = s.part('J11', 'Connector_Generic:Conn_01x02', 'Power light', 136, 82)
j.ref_at, j.val_at = (0.4, -1.6, None), (0.4, 2.6, None)
s.wire(b, j.pin(1))
d2 = s.part('D2', 'Device:LED', 'Red 5 mm', 126, 84.5, rot=90)
d2.ref_at, d2.val_at = (1.0, -0.5, 'right'), (1.0, 0.5, 'right')
d2.on_board = False
s.wire((126, 82), d2.pin(2))
s.wire(d2.pin(1), (126, 88), (131, 88))
s.wire(j.pin(2), (131, 83), (131, 88))
s.power('GND', (129, 88))
s.text('SUPPLY  (power light)', (110, 77), 1.8)
s.text('D2 is on the panel, wired to J11. About 2 mA.', (116, 78.5))     # beside the heading, clear of the title block

# =====================================================================
# Preamp bench fixtures. Added after the power amp so that the reference
# numbers of the amplifier parts do not move.
# =====================================================================
s = pre
# test input: with nothing in the jack, its switch contact joins the tip to
# this network, a bench stand-in for a guitar's source impedance
s.wire(J1_TN, (14, 62), (17.5, 62))
_, a, b = two(s, R, '6.8k', 19, 62, horiz=True)
_, ca, cb = two(s, C, '560p', 14, 65)
s.wire((14, 62), ca)
s.power('GND', cb)
j9 = s.part('J9', 'Connector_Generic:Conn_01x02', 'Test in', 26, 62)
j9.ref_at, j9.val_at = (0.4, -1.6, None), (0.4, 2.6, None)
s.wire(b, j9.pin(1))
s.wire(j9.pin(2), (23, 63), (23, 65))
s.power('GND', (23, 65))
s.text('TEST INPUT: generator on J9 with the\njack empty. Fit a shunt on J9 for normal use.', (16, 58))
# test load: stands in for the power amp input
jp = s.part('JP1', 'Jumper:Jumper_2_Open', 'Test load', 156, 40)
jp.ref_at, jp.val_at = (0, -2.4, None), (0, -1.5, None)
s.wire((154, 49), (154, 40), jp.pin(1))
_, a, b = two(s, R, '56k', 158, 43)
s.wire(jp.pin(2), a)
s.power('GND', b)

# =====================================================================
# Footprints and BOM data (through-hole). The pots and input jack are
# right-angle board-mount parts on the panel edge of the preamp board; the
# bright switch and the power entry parts are on the panel, on wires.
# =====================================================================
TO92 = 'Package_TO_SOT_THT:TO-92_Inline_Wide'   # 2.54 mm pad pitch, for home etching
TO126 = 'Package_TO_SOT_THT:TO-126-3_Vertical'
TO220 = 'Package_TO_SOT_THT:TO-220-3_Vertical'
WIRE2 = 'Connector_Wire:SolderWire-0.5sqmm_1x02_P4.6mm_D0.9mm_OD2.1mm'
WIRE3 = 'Connector_Wire:SolderWire-0.5sqmm_1x03_P4.6mm_D0.9mm_OD2.1mm'
FILM = 'Capacitor_THT:C_Rect_L7.2mm_W%smm_P5.00mm_FKS2_FKP2_MKS2_MKP2'

# value -> (footprint, spec, manufacturer, part number)
SEMIS = {
    'MMBFJ201': ('Package_TO_SOT_SMD:SOT-23_Handsoldering',
                 'N-channel JFET, SOT-23, pins 1 D, 2 S, 3 G; fitted on the bottom of the board '
                 'in place of Q1 and Q2; buy spares', 'onsemi', 'MMBFJ201'),
    'J201': (TO92, 'Not fitted: TO-92 alternate position for Q12 and Q13 (J201, pins D-S-G, discontinued)', '', ''),
    '2N3904': (TO92, 'NPN 40 V 200 mA, TO-92, pins E-B-C; straight leads at 1.27 mm, spread the outer '
               'two to the 2.54 mm pads', 'onsemi', '2N3904BU'),
    '2N3906': (TO92, 'PNP 40 V 200 mA, TO-92, pins E-B-C; straight leads at 1.27 mm, spread the outer '
               'two to the 2.54 mm pads', 'onsemi', '2N3906BU'),
    'BD139': (TO126, 'NPN 80 V 1.5 A, TO-126, -16 gain group', 'onsemi', 'BD13916STU'),
    'BD140': (TO126, 'PNP 80 V 1.5 A, TO-126 (ST calls the case SOT-32), -16 gain group; the onsemi '
              'BD14016STU is obsolete', 'STMicroelectronics', 'BD140-16'),
    'TIP41C': (TO220, 'NPN 100 V 6 A, TO-220, on heatsink with insulator', 'onsemi', 'TIP41CG'),
    'TIP42C': (TO220, 'PNP 100 V 6 A, TO-220, on heatsink with insulator', 'onsemi', 'TIP42CG'),
}
ELECTROLYTIC = {
    '10u': ('Capacitor_THT:CP_Radial_D5.0mm_P2.00mm', 'Aluminium electrolytic, 50 V, 5 mm dia, 2 mm pitch'),
    '22u': ('Capacitor_THT:CP_Radial_D5.0mm_P2.00mm', 'Aluminium electrolytic, 50 V, 5 mm dia, 2 mm pitch'),
    '100u': ('Capacitor_THT:CP_Radial_D8.0mm_P3.50mm', 'Aluminium electrolytic, 50 V, 8 mm dia, 3.5 mm pitch'),
    '220u': ('Capacitor_THT:CP_Radial_D10.0mm_P5.00mm', 'Aluminium electrolytic, 50 V, 10 mm dia, 5 mm pitch (no 8 mm part is stocked at this value and voltage)'),
    '2200u 50V': ('Capacitor_THT:CP_Radial_D16.0mm_P7.50mm', 'Aluminium electrolytic, 50 V, 16 mm dia, 7.5 mm pitch, ripple 1.5 A or more'),
}
TRIMMERS = {'50k': '3296W-1-503LF', '500': '3296W-1-501LF'}


def yageo_mfr25(value):
    """Yageo MFR-25 part number for a 0.25 W 1 % value written as 2.2k, 680, 1M.
    Every value used here was found on Digi-Key on 26 December 2026."""
    if value[-1] in 'kM':
        num, unit = value[:-1], value[-1].upper()
        code = num.replace('.', unit) if '.' in num else num + unit
    else:
        code = value + 'R'
    return 'MFR-25FBF52-' + code


# value -> (manufacturer, part number, note). Checked on Digi-Key, 26 December 2026
CERAMIC = {
    '100p': ('TDK', 'FG28C0G1H101JNT00', ''),
    '220p': ('TDK', 'FG28C0G1H221JNT00', ''),
    '470p': ('TDK', 'FG28C0G1H471JNT00', ''),
    '560p': ('TDK', 'FG28C0G1H561JNT00', ''),
}
FILMS = {
    '22n': ('WIMA', 'MKS2C022201A00JSSD'),
    '47n': ('WIMA', 'MKS2C024701A00JSSD'),
    '100n': ('WIMA', 'MKS2C031001A00JSSD'),
    '1u': ('KEMET', 'R82DC4100AA60J'),
}
# Case sizes read from the suppliers' parameter data, 26 December 2026
ELECTROLYTIC_MPN = {
    '10u': ('Wurth', '860160672009'),            # 5 x 11 mm, 2 mm pitch, 105 C
    '22u': ('Wurth', '860160672011'),             # WCAP-ATLL, 5 x 11 mm, 2 mm pitch, straight leads, 105 C
                                                 # (the KEMET EST226M050AC3JA first listed has leads formed to 5 mm)
    '100u': ('Nichicon', 'UPW1H101MPD'),         # 8 x 11.5 mm, 3.5 mm pitch
    '220u': ('Nichicon', 'UHE1H221MPD'),         # 10 x 16 mm, 5 mm pitch
    '2200u 50V': ('Nichicon', 'UHW1H222MHD'),    # 16 x 33.5 mm, 7.5 mm pitch, 2.5 A ripple
}
HEADER = ('Wurth', '61304011121')    # 40-way strip, cut to length
TERM2 = 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal'
HDR2 = 'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical'
PTD901 = 'amp:Potentiometer_Bourns_PTD901_Horizontal'
# value -> part number. Both in stock at Mouser on 26 December 2026. In the Bourns
# part number the digit after the dash is the tolerance (1 = 10 %, 2 = 20 %) with
# the same pins, so the two share a footprint (PTD90 data sheet, rev. 04/24).
POTS = {'500k log': 'PTD901-1015K-A504', '100k log': 'PTD901-2015K-A104'}
OTHER = {
    'J1': ('Connector_Audio:Jack_6.35mm_Neutrik_NMJ4HCD2_Horizontal',
           '6.35 mm mono switched jack, horizontal PCB mount, nut included; panel hole 11.4 mm',
           'Neutrik', 'NMJ4HCD2'),
    'SW1': (WIRE2, 'SPDT miniature toggle, on-on, 5 A, panel mount, 1/4-40 bushing, 6.35 mm hole (the panel cuts 6.5 mm); '
            'wired to pads', 'E-Switch', '100SP1T1B1M1QEH'),
    'J2': (TERM2, 'Screw terminal block, 2 way, 5.0 mm pitch, Phoenix MKDS 1,5/2 (speaker)',
           'Phoenix Contact', '1715022'),
    'J3': (TERM2, 'Screw terminal block, 2 way, 5.0 mm pitch, Phoenix MKDS 1,5/2 (36 V in)',
           'Phoenix Contact', '1715022'),
    'J4': (WIRE2, 'Wire pads: signal and ground to the power amp board', '', ''),
    'J5': (WIRE2, 'Wire pads: 36 V and ground from the power amp board', '', ''),
    'J6': (WIRE2, 'Wire pads: signal and ground from the preamp board', '', ''),
    'J8': (WIRE2, 'Wire pads: 36 V and ground to the preamp board', '', ''),
    'J9': (HDR2, 'Pin header, 2 way, 2.54 mm, with a jumper shunt: generator input '
           '(pin 1 signal, pin 2 ground); shunt fitted for normal use', '', ''),
    'JP2': (HDR2, 'Pin header, 2 way, 2.54 mm, with a jumper shunt rated 3 A: fitted for a '
            'stiff supply, removed for sag', '', ''),
    'JP3': (HDR2, 'Pin header, 2 way, 2.54 mm, with a jumper shunt: insert point before '
            'the master volume', '', ''),
    'JP4': (HDR2, 'Pin header, 2 way, 2.54 mm, with a jumper shunt: insert point between '
            'stage 2 and the tone stack', '', ''),
    'JP5': (HDR2, 'Pin header, 2 way, 2.54 mm, with a jumper shunt: feedback capacitor to '
            'ground (normal)', '', ''),
    'JP6': (HDR2, 'Pin header, 2 way, 2.54 mm, no shunt: feedback capacitor to the speaker '
            'return (current feedback); move the shunt here from JP5', '', ''),
    'JP10': (HDR2, 'Pin header, 2 way, 2.54 mm, with a jumper shunt: insert point at the '
             'power amp input, before the input capacitor', '', ''),
    'JP11': (HDR2, 'Pin header, 2 way, 2.54 mm, with a jumper shunt: insert point in the '
             'feedback leg to ground, between the 220 ohm resistor and its capacitor', '', ''),
    'J17': ('Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical',
            'Pin header, 1 way, 2.54 mm: ground for a circuit on insert F', '', ''),
    'J18': ('Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical',
            'Pin header, 1 way, 2.54 mm: ground for a circuit on insert G', '', ''),
    'JP7': (HDR2, 'Pin header, 2 way, 2.54 mm, with a jumper shunt: insert point between '
            'stage 1 and the gain control', '', ''),
    'JP8': (HDR2, 'Pin header, 2 way, 2.54 mm, with a jumper shunt: insert point between '
            'the tone stack and the recovery stage', '', ''),
    'JP9': (HDR2, 'Pin header, 2 way, 2.54 mm, with a jumper shunt: insert point between '
            'Q3 and Q4 (9.6 V DC on both pins)', '', ''),
    'J14': ('Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical',
            'Pin header, 1 way, 2.54 mm: ground for a circuit on insert A', '', ''),
    'J15': ('Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical',
            'Pin header, 1 way, 2.54 mm: ground for a circuit on insert C', '', ''),
    'J16': ('Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical',
            'Pin header, 1 way, 2.54 mm: ground for a circuit on insert D', '', ''),
    'J12': ('Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical',
            'Pin header, 1 way, 2.54 mm: ground for a circuit on insert B', '', ''),
    'J13': ('Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical',
            'Pin header, 1 way, 2.54 mm: ground for a circuit on insert E', '', ''),
    'J10': ('Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical',
            'Pin header, 4 way, 2.54 mm: 36 V, 24 V, 12 V, ground for add-on circuits', '', ''),
    'R37': ('Resistor_THT:R_Axial_Power_L48.0mm_W12.5mm_P55.88mm',
            '10 ohm, 10 W, wirewound in a cement case, axial, 48 x 10 x 9 mm (sag resistor)',
            'TE Connectivity', 'SQPW1010RJ'),
    'R41': ('Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal',
            'Not fitted; shorted by JP12. To reduce stage 2 gain, cut the JP12 bridge and fit '
            '220 ohm to 1 k here (in series with C3)', '', ''),
    'JP12': ('Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm',
             'Solder jumper on the bottom of the board, bridged in copper: shorts R41. Cut the '
             'bridge to bring R41 into circuit; a blob of solder closes it again. No part to buy',
             '', ''),
    'R40': ('Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal',
            'Wire link; 1 k here, with C27, if an input RF filter is needed', '', ''),
    'C27': ('Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm',
            'Not fitted; 220 pF C0G here, with R40 = 1 k, for an input RF filter', '', ''),
    'R38': ('Resistor_THT:R_Axial_DIN0414_L11.9mm_D4.5mm_P15.24mm_Horizontal',
            'Wire link; 0.33 ohm 2 W here (same part as R31, R32; about 0.6 W at full power) for current feedback', '', ''),
    'C26': ('Capacitor_THT:CP_Radial_D18.0mm_P7.50mm',
            'Aluminium electrolytic, 4700 uF 50 V, 18 x 40 mm, 7.5 mm pitch (sag reservoir)',
            'Rubycon', '50PK4700MEFC18X40'),
    'JP1': (HDR2, 'Pin header, 2 way, 2.54 mm, with a jumper shunt: fitted only when '
            'the power amp is not connected', '', ''),
    'J7': ('', 'DC jack 5.5 x 2.5 mm, panel mount, 5 A, 5/16-32 thread 5.5 mm long, nut on '
           'the outside; round hole 8.0 mm; body 11 mm dia, 21 mm deep behind the panel. Lugs: '
           'centre pin, sleeve, sleeve shunt (not used). Switchcraft\'s catalogue rates '
           'the contacts 5 A at 12 V DC resistive (distributors list 48 V); no panel jack Mouser sells '
           'is rated for 36 V, so plug in before switching the supply on. Only about 2.5 mm of thread '
           'is left on a 3 mm panel: fit the nut without the washer if needed', 'Switchcraft', '712A'),
    'F1': ('', 'Panel fuse holder, Schurter FEF, for a 5 x 20 mm fuse (hole 12.7 mm with 12.0 mm flat). '
           'The fuse is a separate line: Schurter 0001.2509, 3.15 A slow-blow, rated 300 V DC',
           'Schurter', '0031.1081'),
    'SW2': ('', 'SPST toggle, 6 A 125 V AC/DC, panel mount, 12.7 mm hole', 'Carling', '110-63'),
    'H1': ('', 'M4 x 16 screw, two nuts, washers and a solder tag (earth stud)', '', ''),
    'J11': (WIRE2, 'Wire pads: power light on the panel (pin 1 to the LED anode)', '', ''),
    'D2': ('', 'LED, 5 mm, red, high efficiency (100 mcd at 2 mA), in a panel clip for a '
           '6.9 mm hole (Essentra LEDCR-174 clip and ring)', 'Kingbright', 'WP7113LSURDK'),
    'D1': ('Diode_THT:D_DO-201AD_P15.24mm_Horizontal', 'Schottky rectifier 5 A 60 V, DO-201AD, in series with the '
           'supply (reverse polarity protection; 0.65 V at 5 A)', 'Vishay', 'SB560-E3/54'),
    'D3': ('Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal', 'Signal diode 100 V 200 mA, DO-35: Q5 reverse '
           'base-emitter clamp, cathode to the emitter', 'onsemi', '1N4148'),
    'U1': (TO92, '24 V 100 mA regulator, TO-92, 40 V maximum input (the -AP suffix is the '
           'taped, formed-lead version, the one Digi-Key stocks)', 'STMicroelectronics', 'L78L24ACZ-AP'),
    'U2': (TO92, '12 V 100 mA regulator, TO-92 (the -AP suffix is the formed-lead version, which '
           'drops into the 2.54 mm pads like U1)', 'STMicroelectronics', 'L78L12ACZ-AP'),
}


def annotate(p):
    lib, v = p.lib_id, p.value
    if lib.startswith('power:'):
        return
    spec = mfr = mpn = ''
    if p.ref in OTHER:
        fp, spec, mfr, mpn = OTHER[p.ref]
    elif v in SEMIS:
        fp, spec, mfr, mpn = SEMIS[v]
    elif lib == R:
        if '2W' in v:
            fp = 'Resistor_THT:R_Axial_DIN0414_L11.9mm_D4.5mm_P15.24mm_Horizontal'
            spec = '0.33 ohm, 2 W (it dissipates about 0.3 W), 5 %, metal oxide, axial, body 12 x 4 mm'
            mfr, mpn = 'KOA Speer', 'MOSX2CT52RR33J'
        elif '1W' in v:
            fp = 'Resistor_THT:R_Axial_DIN0411_L9.9mm_D3.6mm_P12.70mm_Horizontal'
            spec = '10 ohm, 1 W, 5 %, metal film or oxide, axial, body 10 x 3.6 mm or less'
            mfr, mpn = 'Vishay', 'PR01000101009JR500'
        else:
            fp = 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal'
            spec = 'Metal film, 1 %, 0.25 W, axial'
            if v not in ('link', 'n.f.'):
                mfr, mpn = 'Yageo', yageo_mfr25(v)
    elif lib == C:
        if v.endswith('p'):
            fp = 'Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm'
            spec = 'C0G/NP0 ceramic, 5 %, 50 V or more, 5 mm pitch'
            if v in CERAMIC:
                mfr, mpn = CERAMIC[v][:2]
                spec += CERAMIC[v][2]
        elif v == '1u':
            fp = FILM % '5.5'
            spec = 'Polyester film, 63 V, 5 %, 5 mm pitch, body 7.2 x 5.0 mm'
            mfr, mpn = FILMS[v]
        else:
            fp = FILM % '2.5'
            spec = 'Polyester film, 63 V or more, 5 %, 5 mm pitch, body 7.2 x 2.5 mm'
            mfr, mpn = FILMS[v]
    elif lib == CP:
        fp, spec = ELECTROLYTIC[v]
        mfr, mpn = ELECTROLYTIC_MPN.get(v, ('', ''))
    elif lib == POT:
        fp = PTD901
        spec = ('9 mm right-angle pot, M7 bushing 5 mm long, 15 mm knurled shaft, audio taper; '
                'panel hole 7.2 mm and a slot for the locating tab; nut without the washer '
                '(2 mm of thread stands proud of a 3 mm panel)')
        mfr, mpn = 'Bourns', POTS[v]
    elif lib == TP:
        fp = 'TestPoint:TestPoint_Keystone_5000-5004_Miniature'
        gnd = v == 'GND'
        spec = ('Test point loop, 1.05 mm hole, %s; expected DC level %s. '
                'A loop of component lead also works' % ('black' if gnd else 'red', p.level))
        mfr, mpn = 'Keystone', '5001' if gnd else '5000'
    elif lib == TRIM:
        fp = 'Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical'
        spec = 'Multi-turn cermet trimmer, top adjust'
        mfr, mpn = 'Bourns', TRIMMERS[v]
    else:
        raise ValueError('no footprint rule for %s %s' % (p.ref, lib))
    if not mpn and 'Pin header' in spec:
        mfr, mpn = HEADER
        spec += '; cut from a 40-way strip'
    if 'jumper shunt' in spec and 'no shunt' not in spec:
        spec += ' (shunt: Wurth 60900213421, 3 A)'
    if p.ref in SOCKETED:
        spec += ('; fit in two single machine-pin sockets, or a 3-way socket strip with the '
                 'middle pin pulled (5 mm pitch), so the value can be changed')
    p.footprint = fp
    p.fields.update({'Spec': spec, 'Manufacturer': mfr, 'MPN': mpn})


SOCKETED = ('C3', 'C5',          # voicing parts, swapped by ear
            'C20')               # power amp compensation, in case the built amp rings
BOARDS = (pre, pa)
for sh in BOARDS:
    for p in sh.parts:
        annotate(p)

if __name__ == '__main__':
    for sh in BOARDS:
        for m in sh.check():
            print(sh.name, m)
        print('wrote', sh.write(OUT))
        pro = os.path.join(OUT, sh.name + '.kicad_pro')
        if not os.path.exists(pro):
            json.dump({'meta': {'filename': sh.name + '.kicad_pro', 'version': 3}},
                      open(pro, 'w'), indent=2)

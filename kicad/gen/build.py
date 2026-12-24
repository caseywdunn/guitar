"""Generate the amplifier schematics, one KiCad project per board
(kicad/preamp.kicad_sch and kicad/poweramp.kicad_sch).

Run from this directory:  python3 build.py
The circuit matches sim/preamp.cir and sim/poweramp.cir; each part carries a
hidden SimRef field naming its element in those netlists, which check.py uses
to compare the two. Regenerating overwrites edits made in the KiCad GUI.
"""
import datetime
import json
import os
from schgen import Sheet, uid

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATE = '2026-12-23'

R, C, CP = 'Device:R', 'Device:C', 'Device:C_Polarized'
POT, TRIM = 'Device:R_Potentiometer', 'Device:R_Potentiometer_Trim'
JFET = 'Device:Q_NJFET_DSG'



def sub(name, title):
    """One root sheet, and so one project and one board, per call."""
    s = Sheet(name, name, title, paper='A3')
    s.date = DATE
    return s


class Numberer:
    """Hands out R1, C1, ... across the whole project."""
    def __init__(self):
        self.n = {}

    def __call__(self, prefix):
        self.n[prefix] = self.n.get(prefix, 0) + 1
        return '%s%d' % (prefix, self.n[prefix])


num = Numberer()


def two(sheet, lib, value, x, y, horiz=False, simref=None, flip=False):
    """Place a two-terminal part; returns (part, first end, second end).

    Vertical: first end is the top. Horizontal: first end is the left.
    For polarised capacitors the first end is positive unless flip is set.
    """
    prefix = 'R' if lib == R else 'C'
    rot = 90 if horiz else 0
    if flip:
        rot += 180
    p = sheet.part(num(prefix), lib, value, x, y, rot, simref=simref)
    a, b = p.pin(1), p.pin(2)
    if flip:
        a, b = b, a
    return p, a, b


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
s.wire(j.pin('TN'), (14, 53))
s.wire(j.pin('S'), (16, 49), (16, 53), (14, 53))
s.power('GND', (14, 53))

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
_, a, b = two(s, R, '15k', 34, 43, simref='Rd1')
s.wire(b, q1.pin(1))
s.wire(a, (34, 40))
s.power('+12V', (34, 40))
_, a, b = two(s, C, '22n', 40, 46, horiz=True, simref='C1')
s.wire((34, 46), a)

# gain pot and bright switch
rv1 = s.part('RV1', POT, '500k log', 46, Y, simref='Rpa,Rpb')
rv1.val_at, rv1.ref_at = (-1.0, 0.9, 'right'), (-1.0, -0.1, 'right')
s.wire(b, (46, 46), rv1.pin(1))
s.wire(rv1.pin(3), (46, 53))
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
s.wire(cb, (77, 58.5), (72, 58.5))
_, a, b = two(s, R, '22k', 72, 43, simref='Rd2')
s.wire(b, q2.pin(1))
s.wire(a, (72, 40))
s.power('+12V', (72, 40))
_, a, b = two(s, C, '22n', 78, 46, horiz=True, simref='C2')
s.wire((72, 46), a)

# tone stack
TS = (84, 46)
s.wire(b, TS)
_, a, b = two(s, C, '250p', 89, 40, horiz=True, simref='Ct')
s.wire(TS, (84, 40), a)
rv2 = s.part('RV2', POT, '200k log', 95, 45, simref='Rtu,Rtl')
rv2.val_at, rv2.ref_at = (-1.0, 0.9, 'right'), (-1.0, -0.1, 'right')
s.wire(b, (95, 40), rv2.pin(1))
s.text('TREBLE', (89.3, 47.5))
_, a, b = two(s, R, '100k', 84, 50, simref='Rslope')
s.wire(TS, a)
TJ = (84, 53)
s.wire(b, TJ)
_, a, b = two(s, C, '100n', 89, 53, horiz=True, simref='Cb')
s.wire(TJ, a)
rv3 = s.part('RV3', POT, '200k log', 95, 57, simref='Rbass')
rv3.val_at, rv3.ref_at = (-1.0, 0.9, 'right'), (-1.0, -0.1, 'right')
s.wire(b, (95, 53))
s.wire(rv2.pin(3), rv3.pin(1))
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
s.wire(rv2.pin(2), a)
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
s.wire(b, (120, 49), E3)
s.wire(q3.pin(3), (114, 36))
s.power('+24V', (114, 36))
_, a, b = two(s, R, '10k', 114, 53, simref='Re3')
s.wire(q3.pin(1), a)
s.power('GND', b)

# recovery: Q4 gain stage
_, a, b = two(s, C, '1u', 125, 49, horiz=True, simref='C4')
s.wire((120, 49), a)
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
rv4 = s.part('RV4', POT, '100k log', 150, 49, simref='Rma,Rmb')
rv4.val_at, rv4.ref_at = (-1.0, 0.9, 'right'), (-1.0, -0.1, 'right')
s.wire(b, (150, 45), rv4.pin(1))
s.wire(rv4.pin(3), (150, 52))
s.power('GND', (150, 52))
s.text('MASTER', (144.2, 51.4))
j = s.part('J4', 'Connector_Generic:Conn_01x02', 'To power amp', 158, 49)
j.ref_at, j.val_at = (0.4, -1.6, None), (0.4, 2.6, None)
s.wire(rv4.pin(2), j.pin(1))
s.wire(j.pin(2), (155, 50), (155, 53))
s.power('GND', (155, 53))

s.text('Stage 1: clean, 4.4x', (24, 36), 1.8)
s.text('Stage 2: overdrive, 17x', (62, 36), 1.8)
s.text('Tone stack (Fender two-knob)', (84, 36), 1.8)
s.text('Recovery: follower and gain stage', (112, 28), 1.8)
s.text('JFET stages on +12 V, recovery stage on +24 V. Values and bias targets: PLAN.md.\n'
       'Simulation netlist: sim/preamp.cir. Q1 and Q2 drain resistors are selected or\n'
       'trimmed for 8.3 V and 6.6 V at the drains.\n'
       'RV1 to RV4 and J1 are right-angle board-mount parts along the panel edge; the\n'
       'board hangs from the panel by their nuts. SW1 is on the panel, on two wires.',
       (12, 72))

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
s.text('Supply: 36 V in, 24 V and 12 V regulators', (12, 84), 1.8)

# surface-mount alternates for the JFETs, on the bottom of the board and
# joined to the through-hole positions by net labels: fit one or the other
for alt, orig, x in (('Q12', q1, 92), ('Q13', q2, 108)):
    for n, tag in ((1, 'D'), (2, 'S'), (3, 'G')):
        s.label('%s_%s' % (orig.ref, tag), orig.pin(n))
    a = s.part(alt, JFET, 'MMBFJ201', x, PY)
    a.dnp = True
    d, sp, g = a.pin(1), a.pin(2), a.pin(3)
    s.wire(d, (d[0], d[1] - 2))
    s.label('%s_D' % orig.ref, (d[0], d[1] - 2))
    s.wire(sp, (sp[0], sp[1] + 2))
    s.label('%s_S' % orig.ref, (sp[0], sp[1] + 2))
    s.wire(g, (g[0] - 2, g[1]))
    s.label('%s_G' % orig.ref, (g[0] - 2, g[1]), rot=180, justify='right bottom')
s.text('SMD alternates for Q1 and Q2', (84, 84), 1.8)
s.text('Q12 and Q13 (SOT-23, bottom side) are wired in parallel with Q1 and Q2.\n'
       'Fit the through-hole part or the SMD part, never both.', (84, 98))

# =====================================================================
# Power amplifier
# =====================================================================
pa = sub('poweramp', 'Power amplifier board')
s = pa
s.dy = 8
Y = 50

j = s.part('J6', 'Connector_Generic:Conn_01x02', 'From preamp', 6, Y, rot=180)
j.ref_at, j.val_at = (0, -3.0, None), (0, 2.6, None)
_, a, b = two(s, C, '1u', 16, Y, horiz=True, simref='Cin')
s.wire(j.pin(1), a)
s.wire(j.pin(2), (10, 49), (10, 53))
s.power('GND', (10, 53))

# input bias
s.power('+36V', (24, 22))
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
_, a, b = two(s, R, '220', 37.5, 40, horiz=True, simref='Rg')
s.wire(E1, a)
_, ca, cb = two(s, CP, '220u', 42, 43, simref='Cg')
s.wire(b, (42, 40), ca)
s.power('GND', cb)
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
_, a, b = two(s, R, '680', 50, 45, simref='Rsp2')
s.wire(B3, a)
rv6 = s.part('RV6', TRIM, '250', 50, 50)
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
s.power('+36V', (55, 22))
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
s.power('+36V', (73, 32))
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
s.power('+36V', (87, 36))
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
s.wire(j2.pin(2), (115, 51), (115, 53))
s.power('GND', (115, 53))

s.text('Input and half-rail bias', (12, 18), 1.8)
s.text('Voltage amplifier and bias', (42, 18), 1.8)
s.text('Drivers and outputs', (70, 26), 1.8)
s.text('Q7 mounts on the output heatsink with Q10 and Q11.\n'
       'Set RV6 to maximum resistance (lowest bias) before first power-up, then adjust\n'
       'for 8 to 10 mV across R (0.33 ohm), about 25 to 30 mA. Set RV5 for half rail at\n'
       'the output midpoint. Simulation netlist: sim/poweramp.cir.\n'
       'Optional current feedback: 0.33 ohm in the speaker return, and the bottom of the\n'
       '220 uF feedback capacitor moved from ground to the top of that resistor.',
       (12, 78))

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
s.wire((131, PY), (131, 26))
s.power('+36V', (131, 26))
s.power('PWR_FLAG', (129, PY))
d1 = s.part('D1', 'Diode:1N5404', '1N5404', 131, 32.5, rot=270)
d1.ref_at, d1.val_at = (1.1, -0.5, 'left'), (1.1, 0.5, 'left')
s.wire((131, PY), d1.pin(1))
GR = 36
s.wire(jk.pin(2), (116, 31), (116, GR), (142, GR))
s.wire((131, 34), (131, GR))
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
s.text('Power entry', (110, 22), 1.8)
s.text('J7, F1, SW2 and H1 are on the panel and wired to J3.\n'
       'D1 blows the fuse if the supply is reversed.', (110, 40))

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
                 'N-channel JFET, SOT-23, pins 1 D, 2 S, 3 G; alternate for the TO-92 J201, '
                 'fit one or the other', 'onsemi', 'MMBFJ201'),
    'J201': (TO92, 'N-channel JFET, TO-92, pins D-S-G; verify Idss 0.2-1.0 mA', '', 'J201'),
    '2N3904': (TO92, 'NPN 40 V 200 mA, TO-92, pins E-B-C', 'onsemi', '2N3904BU'),
    '2N3906': (TO92, 'PNP 40 V 200 mA, TO-92, pins E-B-C', 'onsemi', '2N3906BU'),
    'BD139': (TO126, 'NPN 80 V 1.5 A, TO-126, -16 gain group', 'onsemi', 'BD13916STU'),
    'BD140': (TO126, 'PNP 80 V 1.5 A, TO-126, -16 gain group', 'onsemi', 'BD14016STU'),
    'TIP41C': (TO220, 'NPN 100 V 6 A, TO-220, on heatsink with insulator', 'onsemi', 'TIP41CG'),
    'TIP42C': (TO220, 'PNP 100 V 6 A, TO-220, on heatsink with insulator', 'onsemi', 'TIP42CG'),
}
ELECTROLYTIC = {
    '10u': ('Capacitor_THT:CP_Radial_D5.0mm_P2.00mm', 'Aluminium electrolytic, 50 V, 5 mm dia, 2 mm pitch'),
    '22u': ('Capacitor_THT:CP_Radial_D5.0mm_P2.00mm', 'Aluminium electrolytic, 50 V, 5 mm dia, 2 mm pitch'),
    '100u': ('Capacitor_THT:CP_Radial_D8.0mm_P3.50mm', 'Aluminium electrolytic, 50 V, 8 mm dia, 3.5 mm pitch'),
    '220u': ('Capacitor_THT:CP_Radial_D8.0mm_P3.50mm', 'Aluminium electrolytic, 35 V, 8 mm dia, 3.5 mm pitch'),
    '2200u 50V': ('Capacitor_THT:CP_Radial_D16.0mm_P7.50mm', 'Aluminium electrolytic, 50 V, 16 mm dia, 7.5 mm pitch, ripple 1.5 A or more'),
}
TRIMMERS = {'50k': '3296W-1-503LF', '250': '3296W-1-251LF'}
TERM2 = 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal'
PTD901 = 'amp:Potentiometer_Bourns_PTD901_Horizontal'
# value -> part number; stock of these exact numbers is not yet confirmed
POTS = {'500k log': 'PTD901-2020K-A504', '200k log': 'PTD901-2020K-A204',
        '100k log': 'PTD901-2020K-A104'}
OTHER = {
    'J1': ('Connector_Audio:Jack_6.35mm_Neutrik_NMJ4HCD2_Horizontal',
           '6.35 mm mono switched jack, horizontal PCB mount, nut included; panel hole 11.4 mm',
           'Neutrik', 'NMJ4HCD2'),
    'SW1': (WIRE2, 'SPST or SPDT miniature toggle, panel mount, 6.5 mm hole; wired to pads', '', ''),
    'J2': (TERM2, 'Screw terminal block, 2 way, 5.0 mm pitch (speaker)', '', ''),
    'J3': (TERM2, 'Screw terminal block, 2 way, 5.0 mm pitch (36 V in)', '', ''),
    'J4': (WIRE2, 'Wire pads: signal and ground to the power amp board', '', ''),
    'J5': (WIRE2, 'Wire pads: 36 V and ground from the power amp board', '', ''),
    'J6': (WIRE2, 'Wire pads: signal and ground from the preamp board', '', ''),
    'J8': (WIRE2, 'Wire pads: 36 V and ground to the preamp board', '', ''),
    'J7': ('', 'DC jack 5.5 x 2.5 mm, panel mount, 48 V 10 A; hole 10.9 mm with 9.8 mm flats',
           'Tensility', '54-00402'),
    'F1': ('', 'Fuse 5 x 20 mm, 3.15 A slow-blow, in panel holder Schurter FEF '
           '(hole 12.7 mm with 12.0 mm flat)', 'Schurter', '0031.1081'),
    'SW2': ('', 'SPST toggle, 6 A 125 V AC/DC, panel mount, 12.7 mm hole', 'Carling', '110-63'),
    'H1': ('', 'M4 x 16 screw, two nuts, washers and a solder tag (earth stud)', '', ''),
    'D1': ('Diode_THT:D_DO-201AD_P15.24mm_Horizontal', 'Rectifier 3 A 400 V, DO-201AD', '', '1N5404'),
    'U1': (TO92, '24 V 100 mA regulator, TO-92, 40 V maximum input', 'STMicroelectronics', 'L78L24ACZ'),
    'U2': (TO92, '12 V 100 mA regulator, TO-92', 'STMicroelectronics', 'L78L12ACZ'),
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
            spec = '0.33 ohm, 3 W, 5 %, metal oxide or wirewound, axial'
        elif '1W' in v:
            fp = 'Resistor_THT:R_Axial_DIN0411_L9.9mm_D3.6mm_P12.70mm_Horizontal'
            spec = '10 ohm, 2 W, 5 %, metal oxide, axial'
        else:
            fp = 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal'
            spec = 'Metal film, 1 %, 0.25 W, axial'
    elif lib == C:
        if v.endswith('p'):
            fp = 'Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm'
            spec = 'C0G/NP0 ceramic, 5 %, 50 V or more, 5 mm pitch'
        elif v == '1u':
            fp = FILM % '5.5'
            spec = 'Polyester film, 63 V, 5 %, 5 mm pitch; check body width against the part'
        else:
            fp = FILM % '2.5'
            spec = 'Polyester film, 63 V or more, 5 %, 5 mm pitch'
    elif lib == CP:
        fp, spec = ELECTROLYTIC[v]
    elif lib == POT:
        fp = PTD901
        spec = ('9 mm right-angle pot, M7 bushing 7 mm long, 20 mm shaft, audio taper; '
                'panel hole 7.2 mm')
        mfr, mpn = 'Bourns', POTS[v]
    elif lib == TRIM:
        fp = 'Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical'
        spec = 'Multi-turn cermet trimmer, top adjust'
        mfr, mpn = 'Bourns', TRIMMERS[v]
    else:
        raise ValueError('no footprint rule for %s %s' % (p.ref, lib))
    p.footprint = fp
    p.fields.update({'Spec': spec, 'Manufacturer': mfr, 'MPN': mpn})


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

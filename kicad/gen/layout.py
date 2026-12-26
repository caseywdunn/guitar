"""Shared mechanical layout: where the boards and panel parts sit.

Used by pcbgen.py (board placement) and panel.py (panel cut file), so the
panel holes always line up with the board-mount parts.

Panel coordinates (PX): mm from the panel centre, positive to the right when
looking at the outside of the panel. Heights (PZ): mm above the knob line,
which is the panel's horizontal centre line.

Board coordinates: x to the right and y away from the panel, seen from the
component side. Seen from inside, left and right swap, so a board whose
left edge (x = 0) is at panel position PX0 has  x = PX0 - PX.
"""

# ---- panel and cabinet (from cabinet.svg) -----------------------------
PANEL_W, PANEL_H = 324.0, 120.0        # nominal; cut file adds the kerf
CUTOUT_W, CUTOUT_H = 296.0, 92.0       # back-frame opening behind the panel
SCREW_DX, SCREW_DY = 155.0, 106.0      # panel screw grid
SCREW_D = 4.3
MARGIN = 5.0                           # boards stay this far inside the cutout
PANEL_T = 3.0

# ---- part heights above the board top surface (datasheets) ------------
POT_AXIS = 6.5        # Bourns PTD901
JACK_AXIS = 7.53      # Neutrik NMJ4HCD2
POT_FACE_TO_PINS = 5.0
JACK_FACE_TO_ORIGIN = 16.7    # panel rear face to pad T (the footprint origin)
JACK_AXIS_OFFSET = 8.115      # footprint origin to the jack axis

# ---- preamp board ------------------------------------------------------
PRE_W, PRE_D = 150.0, 94.0     # the last 12 mm is the marking strip
PRE_PX0 = 7.0                 # panel position of the board's x = 0 edge
# panel positions of the board-mount parts
PX = {'J1': -128.0, 'RV1': -98.0, 'RV2': -64.0, 'RV3': -34.0, 'RV4': -4.0}
LEGEND = {'J1': 'INPUT', 'RV1': 'GAIN', 'RV2': 'TREBLE', 'RV3': 'BASS', 'RV4': 'MASTER'}


# Board-to-board wire pads sit on the facing edges of the two boards at the
# same distance from the panel, so the wires run straight across the gap.
LINK_Y = {'signal': 13.0, 'power': 30.0}


def pre_x(ref):
    return PRE_PX0 - PX[ref]


PREAMP = {
    'name': 'preamp',
    'title': 'DISCRETE 15 PREAMP',
    'board': 'PREAMP',
    # top silkscreen marking block: top-left corners of the name, the serial label box
    # and the first check box
    'marks': {'name': (13.0, PRE_D - 9.7), 'serial': (44.0, PRE_D - 9.7), 'checks': (95.0, PRE_D - 9.7)},
    'label_at': (75, PRE_D - 8.7),       # centre of the label, in free copper
    'patch': [(31, 4, 30.0, PRE_D - 19.5)],
    'patch_rails': [{0: 'GND', 1: 'GND', 29: '+12V', 30: '+24V'}],   # column: net
    'size': (PRE_W, PRE_D),
    'fixed': [
        ('RV4', pre_x('RV4'), POT_FACE_TO_PINS, 0),
        ('RV3', pre_x('RV3'), POT_FACE_TO_PINS, 0),
        ('RV2', pre_x('RV2'), POT_FACE_TO_PINS, 0),
        ('RV1', pre_x('RV1'), POT_FACE_TO_PINS, 0),
        ('J1', pre_x('J1') - JACK_AXIS_OFFSET, JACK_FACE_TO_ORIGIN, 90),
        # wire pads to the power amp, on the edge that faces it; LINK_Y is shared
        ('J4', 3.5, LINK_Y['signal'], 270), ('J5', 3.5, LINK_Y['power'], 270),
        # insert points A to E and their ground pins, in the gaps between the stages
        ('JP7', 120.5, 29.4, 0), ('J14', 120.5, 36.3, 0),
        ('JP4', 73.0, 14.8, 0), ('J12', 73.0, 21.9, 0),
        ('JP8', 54.0, 39.05, 90), ('J15', 61.5, 39.05, 0),
        ('JP9', 42.8, 46.8, 0), ('J16', 42.8, 53.9, 0),
        ('JP3', 22.0, 6.0, 90), ('J13', 29.5, 6.0, 0),
    ],
    # rear corners rest on the laser-cut ribs; the pots and jack hold the front
    'holes': [(3.5, PRE_D - 3.5), (PRE_W - 3.5, PRE_D - 3.5)],
    'corner_r': 3.5,              # concentric with the mounting holes
    # (x0, y0, width, parts, name): packed left to right, wrapping into rows.
    # A tuple is (part, rotation, True for the bottom side). A group with a name
    # is one stage of the circuit: it gets a box and the name on the top silkscreen.
    # The signal runs from the jack on the right to the master volume on the left;
    # each stage sits behind its own control.
    'groups': [
        # recovery gain stage with its input capacitor, master volume and output
        (7, 10, 30.5, ['JP1', 'R36', 'TP8', 'TP14', 'C12', 'TP7', 'R16', 'R17', 'R18', 'TP30', 'C11', 'Q4', 'R14', 'R15', 'C10'],
         'GAIN STAGE'),
        # tone stack
        (48, 10, 22, ['C5', 'R8', 'C6', 'C7', 'R9', 'TP5', 'TP13'], 'TONE STACK'),
        # bright switch pads and capacitor, then stage 2
        (76, 10, 41.5, ['SW1', 'C2', 'TP3', 'R5', 'Q2', ('Q13', 0, True), 'R6', 'R7', 'RV8', 'TP29', 'TP4', 'C3',
                        ('R41', 0, False), ('JP12', 0, True), 'C4'], 'STAGE 2'),
        # stage 1 and its output capacitor, behind the input jack
        (123.5, 25.5, 23, ['R2', 'R1', 'TP1', 'Q1', ('Q12', 0, True), 'R3', 'R4', 'RV7', 'TP2', 'TP28', 'TP12', 'J9', 'R35', 'C25',
                           'C1'], 'STAGE 1'),
        # follower, behind the tone stack
        (48, 42.5, 22, ['C8', 'R10', 'R11', 'R12', 'C9', 'Q3', 'TP6', 'R13'], 'FOLLOWER'),
        # supply regulators
        (76, 42.5, 41.5, ['TP9', 'R19', 'C13', 'U1', 'TP10', 'C14', 'U2', 'C15', 'R20', 'C16', 'TP11', 'J10'], 'SUPPLY'),
    ],
    # signal path, drawn on the top silkscreen: (from x, y, to x, y). Each insert point and
    # its ground pin stand in the gap beside the arrow they interrupt.
    'arrows': [
        (122.8, 26.3, 118.2, 26.3),     # stage 1 to stage 2, insert A
        (75.3, 11.3, 70.7, 11.3),       # stage 2 to the tone stack, insert B
        (50.0, 36.4, 50.0, 41.7),       # tone stack to the follower, insert C
        (47.3, 43.4, 38.2, 43.4),       # follower to the gain stage, insert D
        (18.5, 9.2, 18.5, 4.2),         # gain stage to the master volume, insert E
    ],
}

# ---- power amp board ---------------------------------------------------
PA_W, PA_D = 125.0, 122.0
PA_PX0 = 142.0                # panel position of the board's x = 0 edge
# Heatsinks: two Aavid (Boyd) 529802B02500G (41.9 x 25.4 mm, 38.1 mm tall, 3.7 K/W), one per
# output transistor. The transistor bolts to the centre web; these are the web centres.
HS = 'amp:Heatsink_Aavid_529802_42x25mm_2xDrill2.7mm'
HS_A, HS_B, HS_Y = 50.5, 99.0, 90.0
HS_WEB, HS_PAD = 0.785, 0.2                    # half web thickness (1.57 mm web); insulating pad
TO220_Y = HS_Y - HS_WEB - HS_PAD - 3.15        # pin row, body in front of the web
TO126_Y = HS_Y + HS_WEB + HS_PAD + 2.0         # pin row, body behind the web

POWERAMP = {
    'name': 'poweramp',
    'title': 'DISCRETE 15 POWER AMP',
    'board': 'POWER AMP',
    'marks': {'name': (50.5, 64.6), 'serial': (75.5, 64.6), 'checks': (8.0, 95.0)},
    'terminals': {'J2': 'SPK', 'J3': '36V'},   # label, with + at pin 1 and - at pin 2
    'label_at': (62, 4.0),        # front strip, clear of parts
    # spare holes, reachable with the board on the panel: (columns, rows, x, y of the first hole)
    'patch': [(32, 3, 36.0, PA_D - 8.0),   # along the back edge, behind the heatsinks
              (7, 5, 3.5, 80.5)],          # on the side, between the capacitors and the terminals
    # column: net. Square holes tied to ground and the supply, labelled on both sides
    'patch_rails': [{0: 'GND', 1: 'GND', 30: '+36V', 31: 'VCC'}, {0: 'GND', 6: 'VCC'}],
    # board-only parts: (footprint, reference, x, y, rotation)
    'extras': [(HS, 'HS1', HS_A, HS_Y, 0), (HS, 'HS2', HS_B, HS_Y, 0)],
    'size': (PA_W, PA_D),
    'fixed': [
        # Q11 on heatsink A; Q10 on heatsink B with the bias transistor Q7 on the
        # other face of the same web, so it follows the output stage's temperature
        ('Q11', HS_A + 2.54, TO220_Y, 180), ('Q10', HS_B + 2.54, TO220_Y, 180),
        ('Q7', HS_B - 2.28, TO126_Y, 0),
        ('C26', 7.3, 21.5, 0),       # sag reservoir, just behind the light and earth stud
        ('J2', 13, PA_D - 9, 0),           # speaker terminal, wire entry facing the back edge
        ('J3', 24.5, PA_D - 9, 0),         # power terminal, beside J2, wire entry facing the back edge
        ('R38', 22.7, 57.0, 270),        # speaker return link or current-sense resistor
        ('R37', 66, 55, 0),          # sag resistor
        ('C24', 7.3, 67, 0),         # 2200 uF output capacitor, behind C26
        ('JP2', 62.1, 51, 0), ('TP27', 62.1, 58.5, 0),   # sag bypass and VCC, at the resistor's end
        ('JP5', 84.5, 45, 90), ('JP6', 91.5, 45, 90),
        # insert G in the feedback leg, and its ground pin
        ('JP11', 77.5, 45, 90), ('J18', 99.5, 45, 0),
        # insert F and its ground pin, between the link pads from the preamp and the input block
        ('JP10', 115.2, 19.5, 0), ('J17', 115.2, 27.0, 0),   # feedback return selector
        ('C23', 4.0, 55.5, 0),         # Zobel capacitor, beside its resistor and clear of the terminal
        ('J11', 3.5, 46.5, 0),   # power light resistor and wire pads
        # wire pads to the preamp, on the edge that faces it
        ('J6', PA_W - 3.5, LINK_Y['signal'], 270), ('J8', PA_W - 3.5, LINK_Y['power'], 270),
        ('R34', 27.8, 59.0, 270),      # Zobel resistor, beside its capacitor and the speaker terminal
        ('TP22', 14.5, 55.7, 0),      # speaker test point, behind the output capacitor
        ('R25', 29, 33, 0),        # Q5 collector load, beside Q6
        ('TP31', 35.0, 20.5, 0),     # Q6 base, just behind Q6
    ],
    'groups': [
        # power entry
        (1.5, 32, 19.5, [('D1', 0), 'TP23', 'TP24', 'TP26', 'R39']),
        # voltage amplifier, bias and drivers
        (25, 11.5, 46, ['Q8', 'TP17', 'R28', 'R29', 'C22', 'C21', 'R26', 'R27', 'RV6',
                      'Q6', 'C20', 'Q9', 'TP18', 'R30']),
        # input and feedback
        (75.5, 11.5, 35, ['R33', 'R24', 'Q5', 'TP16', 'R23', 'C19', 'RV5', 'R22', 'R21', 'C18', ('C17', 90), 'C27', ('R40', 0), 'TP15', 'TP25']),
        # emitter resistors and Zobel, in front of the heatsink
        (35, 44, 38, ['R32', 'TP21', 'R31', 'TP19', 'TP20']),
    ],
    # one box per part of the circuit, named on the top silkscreen: (name, parts)
    'blocks': [
        ('SUPPLY', ['D1', 'TP23', 'TP24', 'TP26', 'R39', 'J11', 'C26']),
        ('VOLTAGE AMP, BIAS, DRIVERS', ['Q8', 'TP17', 'R28', 'R29', 'C22', 'C21', 'R26', 'R27', 'RV6', 'Q6', 'C20', 'Q9',
                                        'TP18', 'R30', 'TP31', 'R25']),
        ('INPUT AND FEEDBACK', ['R33', 'R24', 'Q5', 'TP16', 'R23', 'C19', 'RV5', 'R22', 'R21', 'C18', 'C17', 'C27', 'R40',
                                'TP15', 'TP25', 'JP11', 'J18', 'JP5', 'JP6']),
        ('SPEAKER OUTPUT', ['C24', 'R38', 'R34', 'C23', 'TP22']),
        ('EMITTER RESISTORS', ['R32', 'TP21', 'R31', 'TP19', 'TP20']),
        ('SAG RESISTOR', ['R37', 'JP2', 'TP27']),
        ('OUTPUT STAGE', ['HS1', 'HS2', 'Q10', 'Q11', 'Q7']),
    ],
    # signal path on the top silkscreen: (from x, y, to x, y)
    'arrows': [
        (119.2, 15.3, 111.2, 15.3),     # link pads to the input block, insert F
        (74.8, 17.0, 71.7, 17.0),       # input to the voltage amplifier
        (32.7, 38.0, 32.7, 76.5),       # drivers to the output stage
        (46.0, 76.5, 46.0, 63.0),       # output transistors to their emitter resistors
        (34.3, 58.0, 30.6, 58.0),       # emitter resistors to the output capacitor
    ],
    'holes': [(4.5, 7.5), (PA_W - 4.5, 7.5), (4.5, PA_D - 4.5), (PA_W - 4.5, PA_D - 4.5)],
    # concentric with the two rear holes; the front holes sit 7.5 mm back from
    # the front edge, so those corners take the same radius without being concentric
    'corner_r': 4.5,
}

# ---- panel parts on wires (panel position, height above the knob line) --
WIRED = {
    'SW1': (-81.0, 22.0),     # bright, directly above its pads on the preamp board
    # Power parts, left to right: switch, light, fuse, then the DC input beside the earth stud.
    # The supply wire runs one way, jack to fuse to switch; the switch's wires run back to J3
    # at the board's back edge.
    'SW2': (44.0, 22.0),      # power switch
    'D2': (64.0, 22.0),       # power light; its pads J11 are at panel x 109 to 114
    'F1': (88.0, 22.0),       # fuse holder
    'J7': (116.0, 22.0),      # DC input
    'H1': (138.0, 22.0),      # earth stud
}
# The wired parts sit 22 mm above the knob line, so their bodies clear the
# parts on the boards below them (lowest point about 17 mm above the board).

# ---- board supports: laser-cut ribs under the boards ----------------------
# Each rib is a 3 mm plate standing on edge under a board, at right angles to
# the panel. Two tabs and one M3 screw (captive nut in a T-slot) hold it to
# the panel; the board screws down into T-slots in its top edge. Used by
# panel.py (slots and holes), brackets.py (cut file) and assembly.py (render).
BOARD_T = 1.6
RIB_T = 3.0
RIB_FRONT, RIB_REAR = 30.0, 18.0      # rib height at the panel and at the back of the board
RIB_DROP = 5.0                        # top edge sits this far below the board between the lands
RIB_OVER = 4.0                        # the rib runs this far past the back of the board
RIB_LAND = 4.5                        # half length of a land under a board screw
RIB_TABS = [(7.0, 14.0), (23.0, 29.0)]   # tab positions, mm below the board's underside
RIB_SCREW = 18.5                      # panel screw, mm below the board's underside
BOARD_Z = -POT_AXIS - BOARD_T         # underside of both boards, mm above the knob line
# (name, board, panel x of the rib centre, board depth, y of each board screw)
RIBS = [
    ('A', 'power amp', PA_PX0 - 4.5, PA_D, [7.5, PA_D - 4.5]),
    ('B', 'power amp', PA_PX0 - (PA_W - 4.5), PA_D, [7.5, PA_D - 4.5]),
    ('C', 'preamp', PRE_PX0 - 3.5, PRE_D, [PRE_D - 3.5]),
    ('D', 'preamp', PRE_PX0 - (PRE_W - 3.5), PRE_D, [PRE_D - 3.5]),
]

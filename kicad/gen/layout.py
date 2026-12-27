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
PRE_W, PRE_D = 150.0, 92.0     # the last 12 mm is the marking strip
PRE_PX0 = 7.0                 # panel position of the board's x = 0 edge
# panel positions of the board-mount parts
PX = {'J1': -128.0, 'RV1': -98.0, 'RV2': -64.0, 'RV3': -34.0, 'RV4': -4.0}
LEGEND = {'J1': 'INPUT', 'RV1': 'GAIN', 'RV2': 'TREBLE', 'RV3': 'BASS', 'RV4': 'MASTER'}


# Board-to-board wire pads sit on the facing edges of the two boards at the
# same distance from the panel, so the wires run straight across the gap.
LINK_Y = {'signal': 13.0, 'power': 30.0}
# the wire pads that join the two boards carry the same words on both: (name, pin 1, pin 2)
LINK_NAMES = {'signal': ('SIGNAL', 'SIG', 'GND'), 'power': ('36V', '+36V', 'GND')}
# a reference put by hand where the automatic placing would not: board coordinates of its centre
REF_AT = {'JP2': (65.85, 73.75)}      # above the jumper, inside the SAG RESISTOR box


def pre_x(ref):
    return PRE_PX0 - PX[ref]


PREAMP = {
    'name': 'preamp',
    'title': 'DISCRETE 15 PREAMP',
    'board': 'PREAMP',
    # top silkscreen marking block: top-left corners of the name, the serial label box
    # and the first check box
    'marks': {'name': (14.0, PRE_D - 9.6), 'serial': (38.5, PRE_D - 9.6), 'checks': (87.0, PRE_D - 9.6)},
    'label_at': (75, PRE_D - 8.7),       # centre of the label, in free copper
    'links': {'J4': LINK_NAMES['signal'], 'J5': LINK_NAMES['power']},
    'patch': [(16, 8, 81.0, 55.0)],       # behind stage 2
    'patch_rails': [{0: 'GND', 1: 'GND', 14: '+12V', 15: '+24V'}],   # column: net
    'size': (PRE_W, PRE_D),
    'fixed': [
        ('RV4', pre_x('RV4'), POT_FACE_TO_PINS, 0),
        ('RV3', pre_x('RV3'), POT_FACE_TO_PINS, 0),
        ('RV2', pre_x('RV2'), POT_FACE_TO_PINS, 0),
        ('RV1', pre_x('RV1'), POT_FACE_TO_PINS, 0),
        ('J1', pre_x('J1') - JACK_AXIS_OFFSET, JACK_FACE_TO_ORIGIN, 90),
        # wire pads to the power amp, on the edge that faces it; LINK_Y is shared
        ('J4', 3.5, LINK_Y['signal'], 270), ('J5', 3.5, LINK_Y['power'], 270),
        # insert points A to E and their ground pins, in the gaps between the stages,
        # lying along the signal so each pin is beside the stage it connects to
        ('JP7', 119.0, 30.3, 90), ('J14', 120.9, 35.2, 0),
        ('JP4', 73.5, 16.8, 90), ('J12', 75.4, 21.7, 0),
        ('JP8', 55.0, 42.4, 0), ('J15', 60.5, 43.6, 0),
        ('JP9', 46.2, 41.8, 0), ('J16', 46.2, 49.5, 0),
        ('JP3', 24.0, 3.0, 0), ('J13', 29.5, 5.0, 0),     # E: gain stage to the master volume
    ],
    # rear corners rest on the laser-cut ribs; the pots and jack hold the front
    'inserts': ['JP7', 'JP4', 'JP8', 'JP9', 'JP3'],
    'control_names': [(r, LEGEND[r]) for r in ('RV1', 'RV2', 'RV3', 'RV4')],
    'holes': [(3.5, PRE_D - 3.5), (PRE_W - 3.5, PRE_D - 3.5)],
    'corner_r': 3.5,              # concentric with the mounting holes
    # (x0, y0, width, parts, name): packed left to right, wrapping into rows.
    # A tuple is (part, rotation, True for the bottom side). A group with a name
    # is one stage of the circuit: it gets a box and the name on the top silkscreen.
    # The signal runs from the jack on the right to the master volume on the left;
    # each stage sits behind its own control.
    'groups': [
        # recovery gain stage with its input capacitor, master volume and output
        (10.5, 12.4, 30.5, ['JP1', 'TP8', 'TP14', 'C12', 'TP7', 'TP30', 'R36', 'R16', 'R17', 'R18', 'R14', 'R15', 'C11', 'Q4', 'C10'],
         'GAIN STAGE'),
        # tone stack
        (49, 12.4, 22, ['C5', 'R8', 'C6', 'C7', 'R9', 'TP5', 'TP13'], 'TONE STACK'),
        # bright switch pads and capacitor, then stage 2
        (80, 12.4, 36, ['SW1', 'C2', 'TP3', 'R5', 'Q2', ('Q13', 0, True), 'R6', 'R7', 'RV8', 'TP29', 'TP4', 'C3',
                        ('R41', 0, False), ('JP12', 0, True), 'C4'], 'STAGE 2'),
        # stage 1 and its output capacitor, behind the input jack
        (125.5, 27.9, 23, ['R2', 'R1', 'TP1', 'Q1', ('Q12', 0, True), 'R3', 'R4', 'RV7', 'TP2', 'TP28', 'TP12', 'J9', 'R35', 'C25',
                           'C1'], 'STAGE 1'),
        # follower, behind the tone stack
        (49, 50.3, 22, ['C8', 'R10', 'R11', 'R12', 'C9', 'Q3', 'TP6', 'R13'], 'FOLLOWER'),
        # supply regulators
        (10.5, 46.0, 30.5, ['TP9', ('C29', 90), 'U1', ('C30', 90), 'C14', 'TP10', 'U2', ('C31', 90), 'C15', 'C13', 'C16', 'TP11', 'R19', 'R20', 'J10'], 'SUPPLY'),
    ],
    # signal path on the top silkscreen: (from, to, then the line each leg runs along). The
    # ends land on the box edges. Each insert point stands in the gap beside its arrow.
    'arrows': [
        (('@', 147.3, 17.5), 'STAGE 1', ('x', 147.3)),              # from the input jack
        ('STAGE 1', 'STAGE 2', ('y', 27.0)),                        # insert A
        ('STAGE 2', 'TONE STACK', ('y', 13.5)),                     # insert B
        ('TONE STACK', 'FOLLOWER', ('x', 51.0)),                    # insert C
        ('FOLLOWER', 'GAIN STAGE', ('y', 53.0), ('x', 43.2), ('y', 30.0)),   # insert D
        ('GAIN STAGE', 'J4', ('y', 15.3)),                          # by way of the master volume, out to the power amp
    ],
}

# ---- power amp board ---------------------------------------------------
PA_W, PA_D = 125.0, 126.0
PA_PX0 = 142.0                # panel position of the board's x = 0 edge
# Heatsinks: two Aavid (Boyd) 529802B02500G (41.9 x 25.4 mm, 38.1 mm tall, 3.7 K/W), one per
# output transistor. The transistor bolts to the centre web; these are the web centres.
HS = 'amp:Heatsink_Aavid_529802_42x25mm_2xDrill2.7mm'
HS_A, HS_B, HS_Y = 51.5, 100.0, 97.3
HS_WEB, HS_PAD = 0.785, 0.2                    # half web thickness (1.57 mm web); insulating pad
TO220_Y = HS_Y - HS_WEB - HS_PAD - 3.15        # pin row, body in front of the web
TO126_Y = HS_Y + HS_WEB + HS_PAD + 2.0         # pin row, body behind the web

# nets that carry the output stage and supply currents: wide tracks, and solid ground joins on their parts
POWER = {'VCC', '+36V', '/DC_IN', '/MID', '/SPK', '/SPK_RTN', '/Q10_E', '/Q11_E'}

POWERAMP = {
    'name': 'poweramp',
    'title': 'DISCRETE 15 POWER AMP',
    'board': 'POWER AMP',
    'marks': {'name': (12.0, 1.4), 'serial': (37.0, 1.4), 'checks': (85.5, 1.4)},   # along the front edge
    'terminals': {'J2': 'SPK', 'J3': '36V'},   # label, with + at pin 1 and - at pin 2
    'links': {'J6': LINK_NAMES['signal'], 'J8': LINK_NAMES['power']},
    'label_at': (62, 4.0),        # front strip, clear of parts
    # spare holes, reachable with the board on the panel: (columns, rows, x, y of the first hole)
    'patch': [(32, 3, 36.0, PA_D - 8.0),   # along the back edge, behind the heatsinks
              (7, 5, 3.5, 85.5)],          # on the side, between the capacitors and the terminals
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
        ('C26', 7.3, 23.6, 0),       # sag reservoir, just behind the light and earth stud
        ('J2', 11.5, PA_D - 9, 0),           # speaker terminal, wire entry facing the back edge
        ('J3', 23.0, PA_D - 9, 0),         # power terminal, beside J2, wire entry facing the back edge
        ('R38', 22.7, 58.8, 270),        # speaker return link or current-sense resistor
        ('R37', 66, 66.5, 0),          # sag resistor
        ('C24', 7.3, 70.8, 0),         # 2200 uF output capacitor, behind C26
        ('JP2', 64.6, 76.1, 90), ('TP27', 72.5, 76.1, 0),
        ('TP21', 48.0, 63.1, 0), ('TP19', 52.4, 63.1, 0), ('TP20', 56.8, 63.1, 0),   # below the box title   # sag bypass and VCC, at the resistor's end
        ('JP5', 86.0, 50.6, 90), ('JP6', 93.0, 50.6, 90),
        # insert G in the feedback leg, and its ground pin
        ('JP11', 79.0, 50.6, 90), ('J18', 101.0, 50.6, 0),
        # insert F and its ground pin, between the link pads from the preamp and the input block
        ('JP10', 114.0, 21.0, 90), ('J17', 115.9, 25.9, 0),   # feedback return selector
        ('C23', 4.0, 58.1, 0),         # Zobel capacitor, beside its resistor and clear of the terminal
   # power light resistor and wire pads
        # wire pads to the preamp, on the edge that faces it
        ('J6', PA_W - 3.5, LINK_Y['signal'], 270), ('J8', PA_W - 3.5, LINK_Y['power'], 270),
        ('R34', 27.8, 60.8, 270),      # Zobel resistor, beside its capacitor and the speaker terminal
        ('TP22', 14.5, 58.3, 0),      # speaker test point, behind the output capacitor
        ('R25', 30.2, 37.0, 0),        # Q5 collector load, beside Q6
        ('TP31', 36.2, 23.3, 0),     # Q6 base, just behind Q6
        ('D3', 84.9, 22.5, 0),       # Q5 clamp, just behind Q5: cathode at the emitter end
        ('C28', 97.5, 113.8, 0),     # supply bypass, just behind Q10's heatsink
    ],
    'groups': [
        # power entry
        (1.5, 33.8, 21.5, [('D1', 0), ('R39', 0), 'TP23', 'TP24', 'J11', 'TP26']),
        # voltage amplifier, bias and drivers
        (26.2, 14.3, 46, ['Q8', 'TP17', 'R28', 'R29', 'C22', 'C21', 'R26', 'R27', 'RV6',
                      'Q6', 'C20', 'Q9', 'TP18', 'R30']),
        # input and feedback
        (75.5, 14.3, 35, ['R33', 'R24', 'Q5', 'TP16', 'R23', 'C19', 'RV5', 'R22', 'R21', 'C18', ('C17', 90), 'C27', ('R40', 0), 'TP15', 'TP25']),
        # emitter resistors and Zobel, in front of the heatsink
        (34, 54.6, 38, ['R32', ('R31', 0, False)]),
    ],
    # one box per part of the circuit, named on the top silkscreen: (name, parts)
    'blocks': [
        ('SUPPLY', ['D1', 'TP23', 'TP24', 'TP26', 'R39', 'J11', 'C26']),
        ('VOLTAGE AMP', ['Q8', 'TP17', 'R28', 'R29', 'C22', 'C21', 'R26', 'R27', 'RV6', 'Q6', 'C20', 'Q9',
                                        'TP18', 'R30', 'TP31', 'R25']),
        ('INPUT STAGE', ['R33', 'R24', 'D3', 'Q5', 'TP16', 'R23', 'C19', 'RV5', 'R22', 'R21', 'C18', 'C17', 'C27', 'R40',
                                'TP15', 'TP25', 'JP11', 'J18', 'JP5', 'JP6']),
        ('SPEAKER OUTPUT', ['C24', 'R38', 'R34', 'C23', 'TP22']),
        ('EMITTER RESISTORS', ['R32', 'TP21', 'R31', 'TP19', 'TP20']),
        ('SAG RESISTOR', ['R37', 'JP2', 'TP27']),
        ('OUTPUT STAGE', ['HS1', 'HS2', 'Q10', 'Q11', 'Q7']),
    ],
    # signal path on the top silkscreen: (from, to, the line the arrow runs along)
    'arrows': [
        ('J6', 'INPUT STAGE', ('y', 15.3)),                  # insert F
        ('INPUT STAGE', 'VOLTAGE AMP', ('y', 19.8)),
        ('VOLTAGE AMP', 'OUTPUT STAGE', ('x', 60.3)),   # right of the emitter resistors, so the path does not cross itself
        ('OUTPUT STAGE', 'EMITTER RESISTORS', ('x', 46.0)),
        ('EMITTER RESISTORS', 'SPEAKER OUTPUT', ('y', 66.5)),
        # down to the speaker terminal J2: right of the patch area, then across below it, ending above the SPK label
        ('SPEAKER OUTPUT', ('@', 14.0, 106.3), ('x', 21.5), ('y', 102.0), ('x', 14.0)),
    ],
    'inserts': ['JP10'],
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
    'SW2': (44.0, 25.0),      # power switch, 3 mm higher than the rest so its body clears C19 (17.5 mm tall at most)
    'D2': (64.0, 22.0),       # power light; its pads J11 are at panel x 109 to 114
    'F1': (88.0, 22.0),       # fuse holder
    'J7': (112.0, 22.0),      # DC input: its 21 mm body passes C26 (board x up to 20), 4.5 mm clear
    'H1': (138.0, 22.0),      # earth stud
}
# The wired parts sit 22 mm above the knob line, so their bodies clear the
# parts on the boards below them (lowest point about 17 mm above the board);
# the power switch, the deepest of them, sits at 25 mm.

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

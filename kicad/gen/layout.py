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
PRE_W, PRE_D = 150.0, 70.0
PRE_PX0 = 7.0                 # panel position of the board's x = 0 edge
# panel positions of the board-mount parts
PX = {'J1': -128.0, 'RV1': -98.0, 'RV2': -64.0, 'RV3': -34.0, 'RV4': -4.0}
LEGEND = {'J1': 'INPUT', 'RV1': 'GAIN', 'RV2': 'TREBLE', 'RV3': 'BASS', 'RV4': 'MASTER'}


def pre_x(ref):
    return PRE_PX0 - PX[ref]


PREAMP = {
    'name': 'preamp',
    'title': 'GUITAR AMP PREAMP',
    'label_at': (75, 67.3),       # centre of the label, in free copper
    'size': (PRE_W, PRE_D),
    'fixed': [
        ('RV4', pre_x('RV4'), POT_FACE_TO_PINS, 0),
        ('RV3', pre_x('RV3'), POT_FACE_TO_PINS, 0),
        ('RV2', pre_x('RV2'), POT_FACE_TO_PINS, 0),
        ('RV1', pre_x('RV1'), POT_FACE_TO_PINS, 0),
        ('J1', pre_x('J1') - JACK_AXIS_OFFSET, JACK_FACE_TO_ORIGIN, 90),
    ],
    # (x0, y0, width, parts): packed left to right, wrapping into rows.
    # A tuple is (part, rotation, True for the bottom side).
    'groups': [
        # recovery stage and master volume
        (2, 10, 40, ['J4', 'JP1', 'R36', 'TP8', 'TP14', 'JP3', 'J13', 'C12', 'TP7', 'R16', 'R17', 'R18', 'C11', 'Q4', 'R14', 'R15',
                     'C10', 'R13', 'Q3', 'TP6', 'C9', 'R10', 'R11', 'R12', 'C8']),
        # tone stack
        (46, 10, 32, ['JP4', 'J12', 'C5', 'R8', 'C6', 'C7', 'R9', 'TP5', 'TP13']),
        # bright switch pads and capacitor, then stage 2
        (82, 10, 40, ['SW1', 'C2', 'C1', 'TP3', 'R5', 'Q2', ('Q13', 0, True), 'R6', 'R7', 'TP4', 'C3', 'C4']),
        # stage 1, behind the input jack
        (126, 24, 23, ['R2', 'R1', 'TP1', 'Q1', ('Q12', 0, True), 'R3', 'R4', 'TP2', 'TP12', 'J9', 'R35', 'C25']),
        # supply regulators, along the back
        (46, 40, 78, ['J5', 'TP9', 'R19', 'C13', 'U1', 'TP10', 'C14', 'U2', 'C15', 'R20', 'C16', 'TP11', 'J10']),
    ],
}

# ---- power amp board ---------------------------------------------------
PA_W, PA_D = 125.0, 80.0
PA_PX0 = 142.0                # panel position of the board's x = 0 edge
HS_Y = 60.0                   # pin row of the heatsink transistors

POWERAMP = {
    'name': 'poweramp',
    'title': 'GUITAR AMP POWER AMP',
    'label_at': (75, 5),
    'size': (PA_W, PA_D),
    'fixed': [
        # on the heatsink, metal faces toward the back edge
        ('Q11', 44, HS_Y, 180), ('Q7', 68, HS_Y, 180), ('Q10', 92, HS_Y, 180),
        ('C24', 10, 44, 0),           # 2200 uF, clear of the panel hardware
        ('J2', 13, 69, 0),           # speaker terminal
        ('R38', 9, 58, 0),          # speaker return link or current-sense resistor
        ('R37', 66, 48, 0),          # sag resistor
        ('C26', 109.25, 65, 0),      # sag reservoir
        ('JP2', 72, 37.5, 90), ('TP27', 78, 37.5, 0),
        ('JP5', 62, 32.5, 90), ('JP6', 70, 32.5, 90),   # feedback return selector
        ('C23', 12, 77, 0),          # Zobel capacitor
        ('R39', 33.5, 11.5, 270), ('J11', 28.5, 36, 0),   # power light resistor and wire pads
        ('R34', 24.5, 62.4, 270),    # Zobel resistor, beside its capacitor and the speaker terminal
        ('TP22', 4.5, 66, 0),        # speaker test point, beside the terminal
        ('R25', 41, 31.5, 0),        # Q5 collector load, beside Q6
    ],
    'groups': [
        # power entry
        (10, 10, 24, ['J3', 'D1', 'J8', 'TP23', 'TP24', 'TP26']),
        # voltage amplifier, bias and drivers
        (37, 10, 46, ['Q8', 'TP17', 'R28', 'R29', 'C22', 'C21', 'R26', 'R27', 'RV6',
                      'Q6', 'C20', 'Q9', 'TP18', 'R30']),
        # input and feedback
        (84, 10, 39, ['R33', 'R24', 'C19', 'Q5', 'TP16', 'R23', 'RV5', 'R22',
                      'R21', 'C18', ('C17', 90), 'C27', ('R40', 0), 'J6', 'TP15', 'TP25']),
        # emitter resistors and Zobel, in front of the heatsink
        (30, 40, 40, ['R32', 'TP21', 'R31', 'TP19', 'TP20']),
    ],
    'holes': [(4.5, 4.5), (PA_W - 4.5, 4.5), (4.5, PA_D - 4.5), (PA_W - 4.5, PA_D - 4.5)],
    # heatsink zone behind the transistors
    'notes': [((28, HS_Y + 4.5), (100, PA_D))],
}

# ---- panel parts on wires (panel position, height above the knob line) --
WIRED = {
    'SW1': (-81.0, 22.0),     # bright
    'D2': (16.0, 22.0),       # power light
    'SW2': (40.0, 22.0),      # power switch
    'F1': (72.0, 22.0),       # fuse holder
    'J7': (104.0, 22.0),      # DC input
    'H1': (128.0, 22.0),      # earth stud
}
# The wired parts sit 22 mm above the knob line, so their bodies clear the
# parts on the boards below them (lowest point about 17 mm above the board).

# Angle brackets for the power amp board: positions of the board's two front
# mounting holes on the panel. The hole height depends on the bracket chosen.
PA_BRACKETS = [PA_PX0 - 4.5, PA_PX0 - (PA_W - 4.5)]

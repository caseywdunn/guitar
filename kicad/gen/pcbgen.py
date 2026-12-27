"""Trial placement: write kicad/preamp.kicad_pcb and kicad/poweramp.kicad_pcb.

Run with the system Python, which has KiCad's pcbnew module:
    /usr/bin/python3 pcbgen.py

Each board takes its parts and nets from the schematic (through kicad-cli's
netlist export). Parts on the panel edge are placed at fixed positions that
panel.py also uses for the panel holes; the rest are packed into regions near
the part of the circuit they belong to. Nothing is routed here; route.py
routes a placed board. Both copper layers carry a ground zone; traces go on
the bottom where they can. The boards are for an ordered two-layer board
with silkscreen on both sides (see "Ordered boards" in PLAN.md).
Running this overwrites the board files, including any routing, so name the
board to regenerate:   /usr/bin/python3 pcbgen.py preamp

Board coordinates: x to the right and y away from the panel, seen from the
component side, with the panel edge at y = 0. Seen from outside the cabinet
the boards are mirrored left to right.
"""
import math
import os
import subprocess
import sys
import tempfile
import pcbnew
import sexpr
from sexpr import find
from layout import PREAMP, POWERAMP, POWER
import layout as L

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..'))
SYSLIB = '/usr/share/kicad/footprints/'
BLOCK_MARGIN, BLOCK_TEXT = 0.5, 1.5     # functional block boxes: gap round the parts, name height
BLOCK_HEAD = 2.4                        # band inside the top of a box for its name
VALUE_TEXT, VALUE_LINE = 0.8, 0.13   # part values and part numbers: the smallest text, at the board's limits
BLOCK_LINE, BLOCK_R = 0.3, 1.2          # box line width and corner radius
CONTROL_TEXT, CONTROL_Y = 1.25, 7.7     # control names: height, and distance from the board's front edge
ARROW_LINE, ARROW_HEAD = 0.5, (1.8, 1.8)    # signal arrows: shaft width; head length and width
OX, OY = 40.0, 40.0          # board origin on the page
GAP = 0.9                    # extra space between courtyards in a row, mm
ROW_GAP = 2.3                # between rows: room for a line of part references
mm = pcbnew.FromMM
NAME, REV, AUTHOR, DATE = 'DISCRETE 15', 'A', 'Casey Dunn', '2026-12-25'
CORNER_R = 2.0      # default board corner radius, mm; a board's 'corner_r' overrides it; 0 for square corners
SERIAL_BOX = (45.0, 7.5)      # outlined box for a printed serial number label
# mounting holes (3.2 mm, unplated, for M3): copper kept out to HOLE_CLEAR across, and a silkscreen
# ring HEAD_MAX across for the largest screw head or washer. The preamp's holes are 3.5 mm from two
# edges, which is what limits both figures.
HOLE_CLEAR, HEAD_MAX = 6.5, 5.8
CHECK = 6.35                  # solid boxes to mark by hand
CHECKS = ('BUILT', 'TEST')
FONT = 'Liberation Sans'      # the name only; small text stays in KiCad's stroke font
RING = 0.5                   # least annular ring on two-lead parts, for rework
# Plated hole sizes, where the library footprint's hole is at or under the largest lead the
# data sheets allow (the diagonal of a rectangular lead at both maximum dimensions):
# TO-126 0.90 x 0.63 mm = 1.10; TO-220 narrow section 0.96 x 0.61 mm = 1.14; Keystone asks
# for 1.02 mm; TO-92 0.56 x 0.52 mm = 0.76; the Phoenix terminal's 0.9 mm square pin = 1.27.
# OSH Park's drill tolerance is +/- 0.064 mm.
DRILL = {'TO-126-3_Vertical': 1.2, 'TO-220-3_Vertical': 1.3,
         'TestPoint_Keystone_5000-5004_Miniature': 1.05,
         'TO-92_Inline_Wide': 0.9,
         'TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal': 1.4}
MODELS = {'Heatsink_Aavid_529802_42x25mm_2xDrill2.7mm': 'sk129.wrl',
          'Potentiometer_Bourns_PTD901_Horizontal': 'ptd901.wrl',
          'Jack_6.35mm_Neutrik_NMJ4HCD2_Horizontal': 'nmj4hcd2.wrl'}


def P(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))


def netlist(board):
    out = os.path.join(tempfile.mkdtemp(), board + '.net')
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadsexpr',
                    '-o', out, os.path.join(OUT, board + '.kicad_sch')],
                   check=True, capture_output=True)
    doc = sexpr.parse(open(out).read())
    comps = {}
    for c in find(find(doc, 'components')[0], 'comp'):
        fp = find(c, 'footprint')
        if not fp or not fp[0][1]:
            continue
        ts = find(c, 'tstamps')
        dnp = any(find(q, 'name')[0][1] == 'dnp' for q in find(c, 'property'))
        comps[find(c, 'ref')[0][1]] = (find(c, 'value')[0][1], fp[0][1],
                                       ts[0][1] if ts else '', dnp)
    pads = {}
    for n in find(find(doc, 'nets')[0], 'net'):
        name = find(n, 'name')[0][1]
        for nd in find(n, 'node'):
            pads[(find(nd, 'ref')[0][1], find(nd, 'pin')[0][1])] = name
    return comps, pads


def load(fpid):
    lib, name = fpid.split(':')
    path = os.path.join(OUT, 'amp.pretty') if lib == 'amp' else SYSLIB + lib + '.pretty'
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise KeyError(fpid)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    if name in DRILL:
        for pad in fp.Pads():
            if pad.GetDrillSize().x > 0:
                pad.SetDrillSize(pcbnew.VECTOR2I(mm(DRILL[name]), mm(DRILL[name])))
    if name in MODELS:                 # block models written by assembly.py
        fp.Models().clear()
        md = pcbnew.FP_3DMODEL()
        md.m_Filename = '${KIPRJMOD}/3d/' + MODELS[name]
        md.m_Scale = pcbnew.VECTOR3D(1 / 2.54, 1 / 2.54, 1 / 2.54)
        fp.Models().push_back(md)
    return fp


def bbox(fp):
    """Courtyard box (mm, page coordinates) of a placed footprint."""
    fp.BuildCourtyardCaches()
    b = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    if b.GetWidth() <= 0:
        b = fp.GetCourtyard(pcbnew.B_CrtYd).BBox()
    if b.GetWidth() <= 0:
        b = fp.GetBoundingBox(False)
    t = pcbnew.ToMM
    return t(b.GetLeft()), t(b.GetTop()), t(b.GetRight()), t(b.GetBottom())


def default_rot(fpid):
    return 90 if 'R_Axial' in fpid or 'D_DO' in fpid else 0


def legend(board):
    """Arrange the top silkscreen as a toner legend for the bare top copper.

    Two-lead parts with room between their pads get the reference inside the
    body outline; test points show their name in place of the reference.
    """
    def style(t, size):
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        t.SetTextThickness(mm(0.15))

    for fp in board.GetFootprints():
        if fp.IsFlipped():
            continue
        ref, pads = fp.Reference(), list(fp.Pads())
        if fp.GetReference().startswith('TP'):
            val = fp.Value()
            val.SetLayer(pcbnew.F_SilkS)
            val.SetPosition(ref.GetPosition())
            val.SetVisible(True)
            style(val, 0.8)
            ref.SetVisible(False)
            continue
        style(ref, 0.9)
        if len(pads) == 2:
            a, b = pads[0].GetPosition(), pads[1].GetPosition()
            dx, dy = pcbnew.ToMM(b.x - a.x), pcbnew.ToMM(b.y - a.y)
            if (dx * dx + dy * dy) ** 0.5 >= 7.0:
                ref.SetPosition(pcbnew.VECTOR2I((a.x + b.x) // 2, (a.y + b.y) // 2))
                ref.SetTextAngleDegrees(90 if abs(dy) > abs(dx) else 0)


def rework_pads(board):
    """Enlarge the pads of two-lead parts so they survive repeated desoldering."""
    for fp in board.GetFootprints():
        pads = list(fp.Pads())
        if len(pads) != 2:
            continue
        a, b = pads[0].GetPosition(), pads[1].GetPosition()
        pitch = pcbnew.ToMM(((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5)
        for pad in pads:
            want = pcbnew.ToMM(pad.GetDrillSize().x) + 2 * RING
            size = pad.GetSize(pcbnew.F_Cu)
            w, h = max(pcbnew.ToMM(size.x), want), max(pcbnew.ToMM(size.y), want)
            if pitch - max(w, h) >= 0.8:
                pad.SetSize(pcbnew.F_Cu, pcbnew.VECTOR2I(mm(w), mm(h)))


def terminal_labels(board, spec):
    """Top silkscreen beside each screw terminal: what it is for, with + over pin 1 and - over pin 2."""
    for fp in board.GetFootprints():
        name = spec.get('terminals', {}).get(fp.GetReference())
        if not name:
            continue
        pads = sorted(fp.Pads(), key=lambda p: int(p.GetNumber()))
        a, b = pads[0].GetPosition(), pads[1].GetPosition()
        y = a.y - mm(8.6)                           # just clear of the terminal body, on the side away from the wires
        for text, x, size, thick in (('+', a.x, 1.5, 0.25), ('-', b.x, 1.5, 0.25), (name, (a.x + b.x) // 2, 1.0, 0.15)):
            t = pcbnew.PCB_TEXT(board)
            t.SetText(text)
            t.SetLayer(pcbnew.F_SilkS)
            t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
            t.SetTextThickness(mm(thick))
            t.SetPosition(pcbnew.VECTOR2I(x, y))
            board.Add(t)


def link_labels(board, spec):
    """Top silkscreen at the wire pads that join the boards: each pin's name on the inboard
    side of its pad and the link's name below the pair, the same words on both boards."""
    edge = board.GetBoardEdgesBoundingBox()
    mid = (edge.GetLeft() + edge.GetRight()) // 2

    def text(s, x, y, size, thick, just):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(s)
        t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        t.SetTextThickness(mm(thick))
        t.SetHorizJustify(just)
        t.SetPosition(pcbnew.VECTOR2I(x, y))
        board.Add(t)

    for fp in board.GetFootprints():
        names = spec.get('links', {}).get(fp.GetReference())
        if not names:
            continue
        pads = sorted(fp.Pads(), key=lambda p: int(p.GetNumber()))
        left = pads[0].GetPosition().x < mid                     # on the left edge: names go to the right
        just = pcbnew.GR_TEXT_H_ALIGN_LEFT if left else pcbnew.GR_TEXT_H_ALIGN_RIGHT
        for pad, s in zip(pads, names[1:]):
            c = pad.GetPosition()
            text(s, c.x + (mm(1.9) if left else -mm(1.9)), c.y, 0.8, 0.13, just)
        c = pads[-1].GetPosition()
        text(names[0], c.x - (mm(2.3) if left else -mm(2.3)), c.y + mm(4.9), 1.0, 0.15, just)


def tidy_silk(board):
    """Move each top-side reference or test point name to a clear spot beside its part:
    level, one size, and off pads, other parts, other text and the board edge."""
    t = pcbnew.ToMM
    edge = board.GetBoardEdgesBoundingBox()
    ex0, ey0, ex1, ey1 = t(edge.GetLeft()), t(edge.GetTop()), t(edge.GetRight()), t(edge.GetBottom())

    def box(bb, grow=0.0):
        return (t(bb.GetLeft()) - grow, t(bb.GetTop()) - grow, t(bb.GetRight()) + grow, t(bb.GetBottom()) + grow)

    def hit(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    fps = [f for f in board.GetFootprints() if not f.IsFlipped()]
    pads, yards = [], {}
    for f in fps:
        for p in f.Pads():
            pads.append(box(p.GetBoundingBox(), 0.15))
        f.BuildCourtyardCaches()
        cb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
        if cb.GetWidth() > 0:
            yards[f.GetReference() + str(f.GetPosition())] = (f, box(cb))
    for t0 in board.GetTracks():                      # vias count as pads: no label over one
        if t0.GetClass() == 'PCB_VIA':
            pads.append(box(t0.GetBoundingBox(), 0.15))
    for f in board.GetFootprints():                   # values are on the bottom silkscreen and the legend;
        v = f.Value()                                 # hidden on the fab layer so they do not sit under the references
        if v.GetLayer() in (pcbnew.F_Fab, pcbnew.B_Fab):
            v.SetVisible(False)
        for g in f.GraphicalItems():
            if g.GetClass() == 'PCB_TEXT' and g.GetLayer() in (pcbnew.F_Fab, pcbnew.B_Fab):
                g.SetVisible(False)
    fixed = [box(d.GetBoundingBox(), 0.2) for d in board.GetDrawings() if d.GetLayer() == pcbnew.F_SilkS]
    placed, moved, stuck = [], 0, []
    todo = []
    for f in fps:
        name = f.GetReference()
        if name.startswith(('PATCH', 'MH', 'HS')):
            continue
        field = f.Value() if name.startswith('TP') else f.Reference()
        if not field.IsVisible() or field.GetLayer() != pcbnew.F_SilkS:
            continue
        own = box(f.GetCourtyard(pcbnew.F_CrtYd).BBox())
        if own[2] - own[0] <= 0:
            own = box(f.GetBoundingBox(False, False))
        todo.append((f, field, own, False))
        if name[0] in 'QU' and name[1:].isdigit():
            # a transistor's or regulator's part number, where there is room for it
            v = f.Value()
            v.SetLayer(pcbnew.F_SilkS)
            v.SetVisible(True)
            v.SetTextSize(pcbnew.VECTOR2I(mm(VALUE_TEXT), mm(VALUE_TEXT)))
            v.SetTextThickness(mm(VALUE_LINE))
            v.SetVisible(False)                   # silk.py sets it against the reference once that has settled
    numbers = []
    # references first, so a part number never takes a reference's place
    for f, field, own, extra in sorted(todo, key=lambda q: (q[0].GetReference() not in L.REF_AT, q[3], q[2][1], q[2][0])):
        size = t(field.GetTextSize().x)
        w, h = len(field.GetText()) * size * 0.95 + 0.3, size * 1.35
        if f.GetReference() in L.REF_AT and not extra:              # put by hand
            x, y = L.REF_AT[f.GetReference()]
            x, y = x + OX, y + OY
            field.SetTextAngleDegrees(0)
            field.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
            field.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
            field.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
            placed.append((x - w / 2, y - h / 2, x + w / 2, y + h / 2))
            moved += 1
            continue
        cx, cy = (own[0] + own[2]) / 2, (own[1] + own[3]) / 2
        g = 0.35
        cands = [(cx, own[1] - g - h / 2), (cx, own[3] + g + h / 2),
                 (own[2] + g + w / 2, cy), (own[0] - g - w / 2, cy),
                 (own[0] + w / 2, own[1] - g - h / 2), (own[2] - w / 2, own[1] - g - h / 2),
                 (own[0] + w / 2, own[3] + g + h / 2), (own[2] - w / 2, own[3] + g + h / 2),
                 (own[2] + g + w / 2, own[1] + h / 2), (own[0] - g - w / 2, own[1] + h / 2),
                 (own[2] + g + w / 2, own[3] - h / 2), (own[0] - g - w / 2, own[3] - h / 2)]
        for x, y in cands:
            b = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
            if b[0] < ex0 + 0.6 or b[1] < ey0 + 0.6 or b[2] > ex1 - 0.6 or b[3] > ey1 - 0.6:
                continue
            if any(hit(b, o) for o in pads) or any(hit(b, o) for o in placed) or any(hit(b, o) for o in fixed):
                continue
            if any(hit(b, yb) for g2, yb in yards.values() if g2 is not f):
                continue
            field.SetTextAngleDegrees(0)
            field.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
            field.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
            field.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
            placed.append(b)
            moved += 1
            break
        else:
            if extra:
                field.SetVisible(False)           # no room: the number is on the bottom and the legend
                numbers.append(f.GetReference())
                continue
            placed.append(box(field.GetBoundingBox(), 0.1))
            stuck.append(f.GetReference())
    print('silkscreen: %d labels placed clear, %d left where they were%s' % (
        moved, len(stuck), ' (' + ' '.join(sorted(stuck)) + ')' if stuck else ''))
    if numbers:
        print('silkscreen: no room for the part number of %s' % ' '.join(sorted(numbers)))


def inside_values(board):
    """Print each resistor's and unpolarised capacitor's value inside its outline on the top.

    It guides assembly and is then covered by the part; the reference goes
    beside the part (tidy_silk), where it can still be read for probing.
    Done before routing, so that no via is put under a value."""
    t = pcbnew.ToMM

    def box(bb, grow=0.0):
        return (t(bb.GetLeft()) - grow, t(bb.GetTop()) - grow, t(bb.GetRight()) + grow, t(bb.GetBottom()) + grow)

    def hit(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    for f in board.GetFootprints():
        name = f.GetReference()
        v = f.Value()
        if v.GetLayer() in (pcbnew.F_Fab, pcbnew.B_Fab):
            v.SetVisible(False)
        if f.IsFlipped() or not (name[0] in 'RCD' and name[1:].isdigit() and len(list(f.Pads())) == 2):
            continue
        if str(f.GetFPID().GetLibItemName()).startswith('CP_'):
            # a round can's outline is full of pads and polarity marks: silk.py prints
            # its value against its reference instead, where there is room
            v.SetLayer(pcbnew.F_SilkS)
            v.SetTextSize(pcbnew.VECTOR2I(mm(VALUE_TEXT), mm(VALUE_TEXT)))
            v.SetTextThickness(mm(VALUE_LINE))
            v.SetVisible(False)
            continue
        f.BuildCourtyardCaches()
        own = box(f.GetCourtyard(pcbnew.F_CrtYd).BBox())
        tall = own[3] - own[1] > own[2] - own[0]
        v.SetLayer(pcbnew.F_SilkS)
        v.SetVisible(True)
        v.SetTextSize(pcbnew.VECTOR2I(mm(VALUE_TEXT), mm(VALUE_TEXT)))
        v.SetTextThickness(mm(VALUE_LINE))
        v.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
        v.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
        v.SetTextAngleDegrees(90 if tall else 0)
        v.SetPosition(pcbnew.VECTOR2I(mm((own[0] + own[2]) / 2), mm((own[1] + own[3]) / 2)))
        vb = box(v.GetBoundingBox(), -0.12)
        fits = vb[0] > own[0] and vb[1] > own[1] and vb[2] < own[2] and vb[3] < own[3]
        small = 'DO-35' in str(f.GetFPID().GetLibItemName())      # a glass diode's outline is narrower than the text
        if small or not fits or any(hit(vb, box(p.GetBoundingBox(), 0.1)) for p in f.Pads()):
            v.SetVisible(False)                   # no room inside: the value stays on the bottom and the legend


def bottom_silk(board):
    """Bottom silkscreen: reference and value of each part, and connector pin names."""
    def put(text, pos, size=0.8):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(text)
        t.SetLayer(pcbnew.B_SilkS)
        t.SetMirrored(True)
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        t.SetTextThickness(mm(0.13))
        t.SetPosition(pos)
        board.Add(t)
        return t

    for fp in board.GetFootprints():
        ref, pads = fp.GetReference(), list(fp.Pads())
        if ref == 'MH' or not pads or fp.IsFlipped():      # a part on the bottom prints its own name there
            continue
        cx = sum(p.GetPosition().x for p in pads) // len(pads)
        cy = sum(p.GetPosition().y for p in pads) // len(pads)
        if ref[0] == 'J' and ref[1:].isdigit():
            for p in pads:                        # pin names beyond each end of the connector
                q = p.GetPosition()
                dx, dy = q.x - cx, q.y - cy
                n = max((dx * dx + dy * dy) ** 0.5, 1.0)
                name = p.GetNetname().lstrip('/')
                name = p.GetNumber() if name.startswith('Net-') else name
                put(name, pcbnew.VECTOR2I(int(q.x + dx / n * mm(3.2)), int(q.y + dy / n * mm(3.2))), 0.9)
            continue
        label = ref
        if len(pads) == 2 and ref[0] in 'RC':
            a, b = pads[0].GetPosition(), pads[1].GetPosition()
            if pcbnew.ToMM(((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5) >= 7.0:
                t = put('%s %s' % (ref, fp.GetValue()), pcbnew.VECTOR2I(cx, cy), 0.8)
                t.SetTextAngleDegrees(90 if abs(a.y - b.y) > abs(a.x - b.x) else 0)
                continue
        l, top, r, btm = bbox(fp)
        y = top - 0.2 if top - OY > 2.0 else btm + 1.0      # keep clear of the board edge
        put(label, pcbnew.VECTOR2I(mm((l + r) / 2), mm(y)), 0.8)


def export_legend(name):
    """Top legend at full size, as seen (for checking) and mirrored (to iron on)."""
    out = os.path.join(OUT, 'legend')
    os.makedirs(out, exist_ok=True)
    for suffix, extra in (('', []), ('_mirrored', ['--mirror'])):
        subprocess.run(['kicad-cli', 'pcb', 'export', 'pdf', '--layers', 'F.SilkS,Edge.Cuts',
                        '--black-and-white'] + extra +
                       ['-o', os.path.join(out, '%s_top_legend%s.pdf' % (name, suffix)),
                        os.path.join(OUT, name + '.kicad_pcb')], check=True, capture_output=True)


def build(spec):
    name = spec['name']
    comps, padnets = netlist(name)
    board = pcbnew.NewBoard(os.path.join(OUT, name + '.kicad_pcb'))
    nets = {}

    def net(n):
        if n not in nets:
            nets[n] = pcbnew.NETINFO_ITEM(board, n)
            board.Add(nets[n])
        return nets[n]

    def add(ref, x, y, rot, corner=False, bottom=False):
        """Place by origin, or with the courtyard's top-left at x, y."""
        value, fpid, ts, dnp = comps.pop(ref)
        fp = load(fpid)
        fp.SetReference(ref)
        fp.SetValue(value)
        fp.SetDNP(dnp)                # not fitted, as the schematic marks it
        if ts:
            fp.SetPath(pcbnew.KIID_PATH('/' + ts))
        board.Add(fp)                 # must be on the board before it is flipped
        fp.SetPosition(P(0, 0))
        if bottom:
            fp.Flip(P(0, 0), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(rot)
        if corner:
            l, t, r, b = bbox(fp)
            fp.SetPosition(P(x - (l - OX), y - (t - OY)))
        else:
            fp.SetPosition(P(x, y))
        for pad in fp.Pads():
            n = padnets.get((ref, pad.GetNumber()))
            if n:
                pad.SetNet(net(n))
        l, t, r, b = bbox(fp)
        return l - OX, t - OY, r - OX, b - OY

    extent = [0.0, 0.0]

    def grow(box):
        extent[0] = max(extent[0], box[2])
        extent[1] = max(extent[1], box[3])

    for ref, x, y, rot in spec['fixed']:
        grow(add(ref, x, y, rot))
    for x0, y0, width, refs in (g[:4] for g in spec['groups']):
        cx, cy, rowh = x0, y0, 0.0
        for item in refs:
            ref, rot, bottom = (item + (False,))[:3] if isinstance(item, tuple) else (item, None, False)
            fpid = comps[ref][1]
            rot = default_rot(fpid) if rot is None else rot
            box = add(ref, cx, cy, rot, corner=True, bottom=bool(bottom))
            if box[2] > x0 + width and cx > x0:      # wrap to the next row
                fp = board.FindFootprintByReference(ref)
                cx, cy, rowh = x0, cy + rowh + ROW_GAP, 0.0
                dx, dy = cx - box[0], cy - box[1]
                fp.Move(pcbnew.VECTOR2I(mm(dx), mm(dy)))
                box = (box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy)
            cx = box[2] + GAP
            rowh = max(rowh, box[3] - box[1])
            grow(box)
    if comps:
        raise SystemExit('%s: not placed: %s' % (name, ', '.join(sorted(comps))))

    # insert points: turn each one end for end if that puts its pins nearer what they connect to
    for ref in spec.get('inserts', []):
        fp = board.FindFootprintByReference(ref)

        def reach():
            total = 0.0
            for pad in fp.Pads():
                others = [q.GetPosition() for f in board.GetFootprints() if f is not fp
                          for q in f.Pads() if q.GetNetname() == pad.GetNetname()]
                if others:
                    cx = sum(o.x for o in others) / len(others)
                    cy = sum(o.y for o in others) / len(others)
                    total += math.hypot(pad.GetPosition().x - cx, pad.GetPosition().y - cy)
            return total
        before = reach()
        centre = fp.GetBoundingBox(False).GetCenter()
        fp.Rotate(centre, pcbnew.EDA_ANGLE(180, pcbnew.DEGREES_T))
        if reach() >= before:
            fp.Rotate(centre, pcbnew.EDA_ANGLE(180, pcbnew.DEGREES_T))

    legend(board)
    rework_pads(board)
    bottom_silk(board)
    inside_values(board)

    for fpid, ref, ex, ey, erot in spec.get('extras', []):      # heatsinks: on the board, not in the schematic
        e = load(fpid)
        e.SetReference(ref)
        e.Value().SetVisible(False)
        e.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        e.SetPosition(P(ex, ey))
        e.SetOrientationDegrees(erot)
        board.Add(e)

    w, d = spec['size']
    for hx, hy in spec.get('holes', []):
        h = load('MountingHole:MountingHole_3.2mm_M3')
        h.SetReference('MH')
        h.Reference().SetVisible(False)
        h.SetPosition(P(hx, hy))
        # no copper under the screw head on either side: the ground fill and any track stay
        # outside HOLE_CLEAR, and a ring on the top marks the largest head or washer
        for pad in h.Pads():
            pad.SetLocalClearance(mm(HOLE_CLEAR / 2 - 1.6))
        board.Add(h)
        ring = pcbnew.PCB_SHAPE(board)
        ring.SetShape(pcbnew.SHAPE_T_CIRCLE)
        ring.SetCenter(P(hx, hy))
        ring.SetEnd(P(hx + HEAD_MAX / 2, hy))
        ring.SetLayer(pcbnew.F_SilkS)
        ring.SetWidth(mm(0.15))
        board.Add(ring)

    def shape(layer, kind, a, b, width=0.1):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(kind)
        s.SetStart(P(*a))
        s.SetEnd(P(*b))
        s.SetLayer(layer)
        s.SetWidth(mm(width))
        board.Add(s)
        return s

    corner_r = spec.get('corner_r', CORNER_R)
    if corner_r:
        # rounded corners: four edges and four quarter circles
        r, k = corner_r, corner_r * (1 - 0.5 ** 0.5)
        for a, b in (((r, 0), (w - r, 0)), ((w, r), (w, d - r)), ((w - r, d), (r, d)), ((0, d - r), (0, r))):
            shape(pcbnew.Edge_Cuts, pcbnew.SHAPE_T_SEGMENT, a, b)
        for a, m, b in (((w - r, 0), (w - k, k), (w, r)), ((w, d - r), (w - k, d - k), (w - r, d)),
                        ((r, d), (k, d - k), (0, d - r)), ((0, r), (k, k), (r, 0))):
            arc = pcbnew.PCB_SHAPE(board)
            arc.SetShape(pcbnew.SHAPE_T_ARC)
            arc.SetArcGeometry(P(*a), P(*m), P(*b))
            arc.SetLayer(pcbnew.Edge_Cuts)
            arc.SetWidth(mm(0.1))
            board.Add(arc)
    else:
        shape(pcbnew.Edge_Cuts, pcbnew.SHAPE_T_RECT, (0, 0), (w, d))
    for a, b in spec.get('notes', []):
        shape(pcbnew.Dwgs_User, pcbnew.SHAPE_T_RECT, a, b)

    # board label on the bottom silkscreen, mirrored so it reads from the bottom
    t = pcbnew.PCB_TEXT(board)
    t.SetText('%s  REV %s  %s  %s' % (spec['title'], REV, AUTHOR, DATE))
    t.SetLayer(pcbnew.B_SilkS)
    t.SetMirrored(True)
    t.SetTextSize(pcbnew.VECTOR2I(mm(1.4), mm(1.4)))
    t.SetTextThickness(mm(0.22))
    t.SetPosition(P(*spec['label_at']))
    board.Add(t)

    # top silkscreen marking block: name, board and revision; a box for a serial
    # number label; solid boxes to mark when the board is built and tested
    def top_text(text, x, y, size, bold=False, font=None):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(text)
        t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        t.SetTextThickness(mm(size * (0.2 if bold else 0.14)))
        if font:
            t.SetUnresolvedFontName(font)
            t.ResolveFont(None)
            t.SetBold(bold)
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
        t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_TOP)
        t.SetPosition(P(x, y))
        board.Add(t)

    mk = spec.get('marks')
    if mk:
        x, y = mk['name']
        top_text(NAME, x, y, 2.6, bold=True, font=FONT)
        top_text('%s   REV %s' % (spec['board'], REV), x, y + 4.1, 1.3, bold=True, font=FONT)
        top_text('%s   %s' % (AUTHOR, DATE), x, y + 6.2, 1.0)
        x, y = mk['serial']
        shape(pcbnew.F_SilkS, pcbnew.SHAPE_T_RECT, (x, y), (x + SERIAL_BOX[0], y + SERIAL_BOX[1]), 0.15)
        top_text('S/N', x + 1.0, y + SERIAL_BOX[1] / 2 - 0.5, 0.9)
        x, y = mk['checks']
        for i, cap in enumerate(CHECKS):
            cx = x + i * (CHECK + 2.2)
            s = shape(pcbnew.F_SilkS, pcbnew.SHAPE_T_RECT, (cx, y), (cx + CHECK, y + CHECK), 0.1)
            s.SetFilled(True)
            top_text(cap, cx, y + CHECK + 0.6, 0.85)

    # Didactic layer, top silkscreen: a rounded box round each part of the circuit with its
    # name inside in the bold sans face, and solid arrows for the signal path. Part names and
    # values stay in the stroke font, so the two kinds of marking read apart at a glance.
    fps = [f for f in board.GetFootprints() if not f.GetReference().startswith(('PATCH', 'HS'))]
    solid = {id(f): bbox(f) for f in fps}
    boxes = []
    blocks = [(g[4], [r[0] if isinstance(r, tuple) else r for r in g[3]]) for g in spec['groups'] if len(g) > 4]
    for title, refs in blocks + spec.get('blocks', []):
        bs = [bbox(board.FindFootprintByReference(r)) for r in refs]
        m = BLOCK_MARGIN
        x0, y0 = min(b[0] for b in bs) - m - OX, min(b[1] for b in bs) - m - BLOCK_HEAD - OY
        x1, y1 = max(b[2] for b in bs) + m - OX, max(b[3] for b in bs) + m - OY
        inside = [f.GetReference() for f in fps if f.GetReference() not in refs
                  and solid[id(f)][0] - OX < x1 and x0 < solid[id(f)][2] - OX
                  and solid[id(f)][1] - OY < y1 and y0 < solid[id(f)][3] - OY]
        if inside:
            print('%s: block %s also takes in %s' % (name, title, ' '.join(sorted(inside))))
        for ot, ob in boxes:
            if ob[0] < x1 and x0 < ob[2] and ob[1] < y1 and y0 < ob[3]:
                print('%s: block %s overlaps block %s' % (name, title, ot))
        boxes.append((title, (x0, y0, x1, y1)))
        if os.environ.get('BOXES'):                   # for laying out: where each box came out
            print('box %-28s x %5.1f..%5.1f  y %5.1f..%5.1f' % (title, x0, x1, y0, y1))
        r, k = BLOCK_R, BLOCK_R * (1 - 0.5 ** 0.5)
        for a, b in (((x0 + r, y0), (x1 - r, y0)), ((x1, y0 + r), (x1, y1 - r)),
                     ((x1 - r, y1), (x0 + r, y1)), ((x0, y1 - r), (x0, y0 + r))):
            shape(pcbnew.F_SilkS, pcbnew.SHAPE_T_SEGMENT, a, b, BLOCK_LINE)
        for a, mid, b in (((x1 - r, y0), (x1 - k, y0 + k), (x1, y0 + r)), ((x1, y1 - r), (x1 - k, y1 - k), (x1 - r, y1)),
                          ((x0 + r, y1), (x0 + k, y1 - k), (x0, y1 - r)), ((x0, y0 + r), (x0 + k, y0 + k), (x0 + r, y0))):
            arc = pcbnew.PCB_SHAPE(board)
            arc.SetShape(pcbnew.SHAPE_T_ARC)
            arc.SetArcGeometry(P(*a), P(*mid), P(*b))
            arc.SetLayer(pcbnew.F_SilkS)
            arc.SetWidth(mm(BLOCK_LINE))
            board.Add(arc)
        top_text(title, x0 + 1.0, y0 + 0.75, BLOCK_TEXT, bold=True, font=FONT)

    # plain names for the controls, behind each one: (part, name)
    for ref, text in spec.get('control_names', []):
        c = board.FindFootprintByReference(ref).GetPosition()
        top_text(text, pcbnew.ToMM(c.x) - OX - len(text) * CONTROL_TEXT * 0.37, CONTROL_Y, CONTROL_TEXT, bold=True, font=FONT)

    # signal arrows run from the edge of one box to the edge of the next
    edges = dict(boxes)

    def area(what):
        if isinstance(what, tuple):                     # ('@', x, y): a free end
            return (what[1], what[2], what[1], what[2])
        if what in edges:
            return edges[what]
        l, t, r, btm = bbox(board.FindFootprintByReference(what))
        return (l - OX, t - OY, r - OX, btm - OY)

    def side(bx, lo, hi, toward):                       # the edge of a box nearer a coordinate
        return bx[lo] if abs(bx[lo] - toward) <= abs(bx[hi] - toward) else bx[hi]

    for src, dst, *turns in spec.get('arrows', []):
        sb, db = area(src), area(dst)
        axis, v = turns[0]
        nxt = turns[1][1] if len(turns) > 1 else ((db[0] + db[2]) / 2 if axis == 'y' else (db[1] + db[3]) / 2)
        pts = [(side(sb, 0, 2, nxt), v) if axis == 'y' else (v, side(sb, 1, 3, nxt))]
        for axis, v in turns[1:]:
            pts.append((v, pts[-1][1]) if axis == 'x' else (pts[-1][0], v))
        px, py = pts[-1]
        pts.append((side(db, 0, 2, px), py) if turns[-1][0] == 'y' else (px, side(db, 1, 3, py)))
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        ln = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / ln, (by - ay) / ln
        hx, hy = bx - ARROW_HEAD[0] * ux, by - ARROW_HEAD[0] * uy          # base of the head
        for a, b in zip(pts[:-2], pts[1:-1]):
            shape(pcbnew.F_SilkS, pcbnew.SHAPE_T_SEGMENT, a, b, ARROW_LINE)
        shape(pcbnew.F_SilkS, pcbnew.SHAPE_T_SEGMENT, (ax, ay), (hx, hy), ARROW_LINE)
        head = pcbnew.PCB_SHAPE(board)
        head.SetShape(pcbnew.SHAPE_T_POLY)
        w2 = ARROW_HEAD[1] / 2
        head.SetPolyPoints([P(bx, by), P(hx - w2 * uy, hy + w2 * ux), P(hx + w2 * uy, hy - w2 * ux)])
        head.SetFilled(True)
        head.SetLayer(pcbnew.F_SilkS)
        head.SetWidth(mm(0.1))
        board.Add(head)

    terminal_labels(board, spec)
    link_labels(board, spec)

    # Ground pads of parts on the heavy-current nets (output transistor, reservoir
    # capacitors, power terminals) join the ground copper solidly: a spoke or two
    # is thin for 2 A peaks. They take more heat to solder than the others.
    solid_ground = []
    for f in board.GetFootprints():
        if any(p.GetNetname() in POWER for p in f.Pads()):
            for p in f.Pads():
                if p.GetNetname() == 'GND':
                    p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
                    solid_ground.append('%s.%s' % (f.GetReference(), p.GetNumber()))
    print('solid ground joins:', ' '.join(sorted(solid_ground)) or 'none')

    # ground zones on both layers, with thermal spokes so ground pads solder
    # and desolder easily. Traces go on the bottom, so the top stays whole.
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(net('GND'))
        z.SetZoneName('ground plane' if layer == pcbnew.F_Cu else 'ground fill')
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(mm(0.4))
        z.SetThermalReliefSpokeWidth(mm(0.7))
        z.SetLocalClearance(mm(0.4))
        z.SetMinThickness(mm(0.4))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        o = z.Outline()
        o.NewOutline()
        e = 0.6                       # copper stays this far inside the board edge
        c = e + corner_r              # corners cut back to follow the rounded board corners
        for x, y in ((c, e), (w - c, e), (w - e, c), (w - e, d - c), (w - c, d - e), (c, d - e), (e, d - c), (e, c)):
            o.Append(mm(OX + x), mm(OY + y))
        board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())

    path = os.path.join(OUT, name + '.kicad_pcb')
    pcbnew.SaveBoard(path, board)
    print('%s: parts reach x %.1f, y %.1f on a %g x %g mm board -> %s' % (
        name, extent[0], extent[1], w, d,
        'fits' if extent[0] <= w and extent[1] <= d else 'DOES NOT FIT'))
    return path


if __name__ == '__main__':
    for spec in (PREAMP, POWERAMP):
        if sys.argv[1:] and spec['name'] not in sys.argv[1:]:
            continue
        build(spec)
        export_legend(spec['name'])

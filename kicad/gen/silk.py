"""Find and clear silkscreen collisions on a routed board, both sides.

    /usr/bin/python3 silk.py preamp            report what collides
    /usr/bin/python3 silk.py preamp fix        move the labels that collide, save, report

A label collides when its box touches a pad, a drilled hole, a via, another
label, a silkscreen line (of any part, its own included, or of the board:
boxes, arrows), the board edge, or, on the top, lies under another part's
body. route.py calls declutter() after routing, when the vias are known.

Labels that may move: part references and test point names, and the bottom
side's part and pin names. The titles, arrows, boxes, control names and
patch area labels are fixed, and the labels move away from them. A label
moves the shortest distance that clears it, keeping its angle.
"""
import math
import os
import sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..'))
T = pcbnew.ToMM
GAP = 0.12                     # least space between a label and anything else, mm
LEAD_REACH, LEAD_LINE = 14.0, 0.15   # how far a value may sit from its part on a lead line; the line's width
REACH = 9.0                    # a label moves at most this far; one under a heatsink goes to its edge
SIDES = {pcbnew.F_SilkS: 'top', pcbnew.B_SilkS: 'bottom'}


def rect(bb, grow=0.0):
    return (T(bb.GetLeft()) - grow, T(bb.GetTop()) - grow, T(bb.GetRight()) + grow, T(bb.GetBottom()) + grow)


def hit(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def seg_hits(p, q, half, r):
    """Does the line from p to q, this thick, touch the rectangle r?"""
    x0, y0, x1, y1 = r[0] - half, r[1] - half, r[2] + half, r[3] + half
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for d, lo, hi, s in ((dx, x0, x1, p[0]), (dy, y0, y1, p[1])):
        if abs(d) < 1e-9:
            if s < lo or s > hi:
                return False
        else:
            a, b = (lo - s) / d, (hi - s) / d
            if a > b:
                a, b = b, a
            t0, t1 = max(t0, a), min(t1, b)
            if t0 > t1:
                return False
    return True


def ring_hits(c, rad, half, r):
    """Does a circle's line touch the rectangle r?"""
    nx, ny = min(max(c[0], r[0]), r[2]), min(max(c[1], r[1]), r[3])
    near = math.hypot(c[0] - nx, c[1] - ny)
    far = max(math.hypot(c[0] - x, c[1] - y) for x in (r[0], r[2]) for y in (r[1], r[3]))
    return near <= rad + half and far >= rad - half


class Shape:
    """One silkscreen line, circle, arc or filled area, as a test against a rectangle."""
    def __init__(self, s, owner):
        self.owner = owner
        self.half = T(s.GetWidth()) / 2 + GAP
        self.box = rect(s.GetBoundingBox(), GAP)
        k = s.GetShape()
        pt = lambda v: (T(v.x), T(v.y))
        self.segs, self.ring, self.solid = [], None, False
        if k == pcbnew.SHAPE_T_SEGMENT:
            self.segs = [(pt(s.GetStart()), pt(s.GetEnd()))]
        elif k == pcbnew.SHAPE_T_CIRCLE and not s.IsSolidFill():
            self.ring = (pt(s.GetCenter()), T(s.GetRadius()))
        elif k == pcbnew.SHAPE_T_RECT and not s.IsSolidFill():
            a, b = pt(s.GetStart()), pt(s.GetEnd())
            c = [(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])]
            self.segs = list(zip(c, c[1:] + c[:1]))
        elif k == pcbnew.SHAPE_T_ARC:
            c, a, m, b = pt(s.GetCenter()), pt(s.GetStart()), pt(s.GetArcMid()), pt(s.GetEnd())
            rad = math.hypot(a[0] - c[0], a[1] - c[1])
            ang = [math.atan2(v[1] - c[1], v[0] - c[0]) for v in (a, m, b)]
            pts = []
            for u, v in ((ang[0], ang[1]), (ang[1], ang[2])):     # two halves, each less than a half turn
                d = (v - u + math.pi) % (2 * math.pi) - math.pi
                pts += [(c[0] + rad * math.cos(u + d * i / 6), c[1] + rad * math.sin(u + d * i / 6)) for i in range(7)]
            self.segs = list(zip(pts, pts[1:]))
        else:
            self.solid = True                      # a filled area: its bounding box

    def hits(self, r):
        if not hit(self.box, r):
            return False
        if self.solid:
            return True
        if self.ring:
            return ring_hits(self.ring[0], self.ring[1], self.half, r)
        return any(seg_hits(p, q, self.half, r) for p, q in self.segs)


class Label:
    def __init__(self, item, name, owner, movable):
        self.item, self.name, self.owner, self.movable = item, name, owner, movable
        self.box = self.start = self.measure()

    def measure(self):
        # KiCad's box for a text has room for accents and descenders: trim it to the letters
        trim = min(0.3, 0.16 * T(self.item.GetTextSize().y))
        return rect(self.item.GetBoundingBox(), -trim)

    def at(self, dx, dy):
        b = self.start
        return (b[0] + dx, b[1] + dy, b[2] + dx, b[3] + dy)


class Side:
    """Everything on one side of a board that a label there must keep off."""
    def __init__(self, board, layer):
        self.layer, self.board = layer, board
        top = layer == pcbnew.F_SilkS
        e = board.GetBoardEdgesBoundingBox()
        self.edge = rect(e, -0.5)
        self.copper, self.shapes, self.labels, self.bodies = [], [], [], []
        for f in board.GetFootprints():
            ref = f.GetReference()
            for p in f.Pads():
                if p.GetDrillSize().x > 0 or p.IsOnLayer(pcbnew.F_Cu if top else pcbnew.B_Cu):
                    self.copper.append(('pad %s.%s' % (ref, p.GetNumber()), rect(p.GetBoundingBox(), GAP)))
            if top and not f.IsFlipped() and not ref.startswith(('PATCH', 'MH')):
                f.BuildCourtyardCaches()
                cb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
                if cb.GetWidth() > 0:
                    self.bodies.append((ref, rect(cb)))
            for g in f.GraphicalItems():
                if g.GetLayer() != layer:
                    continue
                if g.GetClass() == 'PCB_SHAPE':
                    self.shapes.append(Shape(g, ref))
                elif g.GetClass() == 'PCB_TEXT' and g.IsVisible():
                    self.labels.append(Label(g, '%s text "%s"' % (ref, g.GetText()), ref, False))
            for fld in f.GetFields():
                if fld.GetLayer() == layer and fld.IsVisible() and fld.GetText():
                    what = fld.GetText() if fld.GetText() == ref else '%s (%s)' % (fld.GetText(), ref)
                    # a value printed inside its part's outline stays there; names may move
                    names = fld.GetText() == ref or ref.startswith('TP')
                    self.labels.append(Label(fld, what, ref, names and not ref.startswith(('PATCH', 'MH'))))
        for t in board.GetTracks():
            if t.GetClass() == 'PCB_VIA':
                self.copper.append(('via', rect(t.GetBoundingBox(), GAP)))
        for d in board.GetDrawings():
            if d.GetLayer() != layer:
                continue
            if d.GetClass() == 'PCB_SHAPE':
                self.shapes.append(Shape(d, None))
            elif d.GetClass() == 'PCB_TEXT' and d.IsVisible():
                # the bottom side's part and pin names may move; titles and the top's explaining text stay
                free = not top and 'DISCRETE' not in d.GetText() and len(d.GetText()) < 16
                self.labels.append(Label(d, '"%s"' % d.GetText(), None, free))

    def trouble(self, lab, box=None):
        """What this label touches: a list of short descriptions."""
        b = box or lab.box
        out = []
        if b[0] < self.edge[0] or b[1] < self.edge[1] or b[2] > self.edge[2] or b[3] > self.edge[3]:
            out.append('the board edge')
        out += [n for n, r in self.copper if hit(b, r)]
        seen = set()
        for s in self.shapes:
            if s.hits(b):
                seen.add('a line of %s' % s.owner if s.owner else 'a box, arrow or frame')
        out += sorted(seen)
        g = (b[0] - GAP, b[1] - GAP, b[2] + GAP, b[3] + GAP)
        out += [o.name for o in self.labels if o is not lab and hit(g, o.box)]
        out += ['under %s' % n for n, r in self.bodies if n != lab.owner and hit(b, r)]
        return out

    def audit(self):
        return [(lab, t) for lab in self.labels for t in [self.trouble(lab)] if t]

    def declutter(self):
        """Move each movable label that collides to the nearest clear spot. Returns the number moved."""
        moved = 0
        for _ in range(3):
            again = False
            for lab in [l for l in self.labels if l.movable]:
                why = self.trouble(lab)
                if not why:
                    continue
                reach = REACH + (22.0 if any(w.startswith('under HS') for w in why) else 0.0)
                spot, r = None, 0.3
                while spot is None and r <= reach:
                    n = max(8, int(r * 10))
                    for k in range(n):
                        a = 2 * math.pi * k / n
                        # try straight up, down and sideways first: a label reads best in line with its part
                        dx, dy = r * math.sin(a), -r * math.cos(a)
                        if not self.trouble(lab, lab.at(dx, dy)):
                            spot = (dx, dy)
                            break
                    r += 0.3
                if spot:
                    p = lab.item.GetPosition()
                    lab.item.SetPosition(pcbnew.VECTOR2I(p.x + pcbnew.FromMM(spot[0]), p.y + pcbnew.FromMM(spot[1])))
                    lab.box = lab.start = lab.measure()
                    moved += 1
                    again = True
            if not again:
                break
        return moved


def attach_numbers(side):
    """Print each transistor's and regulator's part number, and each value that did not fit
    inside its part's outline (electrolytics), against the part's reference where there is
    room: right of it, left, below or above; failing that, in the nearest clear place in
    the same block, with a lead line to the part. Returns the parts left without."""
    without, led = [], []
    # a value printed inside its outline that reaches the part's own pads (small ceramic
    # capacitors) comes out, and is placed against the reference like the others
    for l in list(side.labels):
        if not l.movable and l.item.GetClass() == 'PCB_FIELD' and l.item.GetText() != l.owner \
                and any(w.startswith('pad %s.' % l.owner) for w in side.trouble(l)):
            l.item.SetVisible(False)
            l.item.SetTextAngle(pcbnew.EDA_ANGLE(0, pcbnew.DEGREES_T))
            side.labels.remove(l)
    for f in side.board.GetFootprints():
        ref = f.GetReference()
        if f.IsFlipped() or not (ref[0] in 'QURCD' and ref[1:].isdigit()):
            continue
        mine = [l for l in side.labels if l.item.GetText() == ref and l.owner == ref]
        v = f.Value()
        if not mine or v.GetLayer() != side.layer or v.IsVisible():
            continue
        rb, r = mine[0].box, f.Reference()
        v.SetVisible(True)
        v.SetTextAngle(r.GetTextAngle())
        v.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
        v.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
        lab = Label(v, '%s (%s)' % (v.GetText(), ref), ref, False)
        w, h = lab.box[2] - lab.box[0], lab.box[3] - lab.box[1]
        cx, cy, g = (rb[0] + rb[2]) / 2, (rb[1] + rb[3]) / 2, 0.45
        f.BuildCourtyardCaches()
        ob = rect(f.GetCourtyard(pcbnew.F_CrtYd).BBox())      # failing that, against the part itself
        ox, oy = (ob[0] + ob[2]) / 2, (ob[1] + ob[3]) / 2
        for x, y in ((rb[2] + g + w / 2, cy), (rb[0] - g - w / 2, cy), (cx, rb[3] + g + h / 2), (cx, rb[1] - g - h / 2),
                     (rb[0] + w / 2, rb[3] + g + h / 2), (rb[2] - w / 2, rb[3] + g + h / 2),
                     (rb[0] + w / 2, rb[1] - g - h / 2), (rb[2] - w / 2, rb[1] - g - h / 2),
                     (ox, ob[3] + g + h / 2), (ox, ob[1] - g - h / 2), (ob[2] + g + w / 2, oy), (ob[0] - g - w / 2, oy),
                     (ob[0] + w / 2, ob[3] + g + h / 2), (ob[2] - w / 2, ob[3] + g + h / 2),
                     (ob[0] + w / 2, ob[1] - g - h / 2), (ob[2] - w / 2, ob[1] - g - h / 2)):
            v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
            lab.box = lab.start = lab.measure()
            if not side.trouble(lab):
                side.labels.append(lab)
                break
        else:
            # No room against the reference or the part: print it in the nearest clear
            # place in the same block and draw a lead line from it to the part.
            round_can = str(f.GetFPID().GetLibItemName()).startswith('CP_')
            spot, rad = None, 1.0
            while spot is None and rad <= LEAD_REACH:
                n = max(12, int(rad * 8))
                for k in range(n):
                    a = 2 * math.pi * k / n
                    x, y = ox + rad * math.sin(a), oy - rad * math.cos(a)
                    nv = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
                    if hit(nv, ob) or side.trouble(lab, nv):
                        continue
                    if any(sh.owner is None and sh.hits((min(x, ox), min(y, oy), max(x, ox), max(y, oy)))
                           for sh in side.shapes):
                        continue                  # a box line or an arrow lies between: another block
                    # the lead: from the text's edge to the part's edge, each a little short
                    p = (min(max(ox, nv[0] - 0.3), nv[2] + 0.3), min(max(oy, nv[1] - 0.3), nv[3] + 0.3))
                    q = (min(max(p[0], ob[0] - 0.25), ob[2] + 0.25), min(max(p[1], ob[1] - 0.25), ob[3] + 0.25))
                    if round_can:                 # to the can's circle, not the square around it
                        d = math.hypot(p[0] - ox, p[1] - oy) or 1.0
                        rr = (ob[2] - ob[0]) / 2 - 0.1
                        q = (ox + (p[0] - ox) * rr / d, oy + (p[1] - oy) * rr / d) if d > rr else p
                    ln = math.hypot(q[0] - p[0], q[1] - p[1])
                    steps = max(2, int(ln / 0.3))
                    clear = True
                    for t in range(steps + 1):
                        mx, my = p[0] + (q[0] - p[0]) * t / steps, p[1] + (q[1] - p[1]) * t / steps
                        why = [z for z in side.trouble(lab, (mx - 0.1, my - 0.1, mx + 0.1, my + 0.1))
                               if z != 'a line of %s' % ref]
                        if why:
                            clear = False
                            break
                    if clear:
                        spot = (x, y, p, q, ln)
                        break
                rad += 0.5
            if spot:
                v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(spot[0]), pcbnew.FromMM(spot[1])))
                lab.box = lab.start = lab.measure()
                side.labels.append(lab)
                if spot[4] > 0.4:
                    lead = pcbnew.PCB_SHAPE(side.board)
                    lead.SetShape(pcbnew.SHAPE_T_SEGMENT)
                    lead.SetLayer(side.layer)
                    lead.SetWidth(pcbnew.FromMM(LEAD_LINE))
                    lead.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(spot[2][0]), pcbnew.FromMM(spot[2][1])))
                    lead.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(spot[3][0]), pcbnew.FromMM(spot[3][1])))
                    side.board.Add(lead)
                    side.shapes.append(Shape(lead, ref))
                    led.append(ref)
            else:
                v.SetVisible(False)
                without.append(ref)
    if led:
        print('lead lines to the part for %s' % ' '.join(sorted(led)))
    return without


def declutter(board, quiet=False, numbers=False):
    """Clear both sides; print what moved and what still collides. Returns the collisions left."""
    left = []
    for layer, side_name in SIDES.items():
        s = Side(board, layer)
        before = len(s.audit())
        moved = s.declutter()
        if numbers and layer == pcbnew.F_SilkS:
            none = attach_numbers(s)
            print('part numbers and can values beside their references%s' % ('; no room for ' + ' '.join(sorted(none)) if none else ''))
        after = s.audit()
        print('silkscreen %s: %d labels collided, %d moved, %d still collide' % (side_name, before, moved, len(after)))
        if not quiet:
            for lab, why in after:
                print('  %s%s touches %s' % (lab.name, '' if lab.movable else ' (fixed)', ', '.join(sorted(set(why))[:4])))
        left += after
    return left


def report(board):
    n = 0
    for layer, side_name in SIDES.items():
        found = Side(board, layer).audit()
        print('silkscreen %s: %d labels collide' % (side_name, len(found)))
        for lab, why in found:
            print('  %s%s touches %s' % (lab.name, '' if lab.movable else ' (fixed)', ', '.join(sorted(set(why))[:4])))
        n += len(found)
    return n


if __name__ == '__main__':
    name = sys.argv[1] if len(sys.argv) > 1 else 'preamp'
    path = os.path.join(OUT, name + '.kicad_pcb')
    b = pcbnew.LoadBoard(path)
    if len(sys.argv) > 2 and sys.argv[2] == 'fix':
        declutter(b)
        pcbnew.SaveBoard(path, b)
    else:
        report(b)

"""Place and route a board:   /usr/bin/python3 route.py poweramp

The board is first placed afresh by pcbgen.py, then routed.

A small grid router (0.25 mm grid, A* search). Traces prefer the bottom
copper; the top costs more per millimetre, and a via costs as much as
10 mm of trace, so the top is used for short links where the bottom would
need a long detour. Ground is not
routed: every ground pad is a plated hole that joins the ground zones on
both layers. Net order is tried several ways, in parallel, and the best
result kept. A connection that finds no way through rips up the nets in its
way, is routed, and those nets are routed again.

Running the orders in parallel, ripping up the nets that block a
connection, keeping existing copper and routing only what changed, and
ending with a rule check are ideas taken from Andy Haas's KiCadRoutingTools
(https://github.com/drandyhaas/KiCadRoutingTools, MIT licence), read on
26 December 2026. Only the ideas, from its README and configuration notes:
none of its code is used here, and this is a far simpler router.

The result is remembered (kicad/gen/.route/, not in git). A rerun with the
same pads and obstacles reuses it without searching. A rerun where some
moved keeps every net whose pads are where they were and whose tracks are
still legal, and routes only the rest; if that leaves a connection unmade
the board is routed from scratch instead. FULL=1 always routes from scratch,
which is the result to use for a board that is going to be ordered, since it
does not depend on what was routed before.

After routing, a patch area of spare plated holes is placed in the largest
free space, the zones are refilled, the board is saved and KiCad's design
rule check is run on it.
"""
import collections
import hashlib
import multiprocessing
import pickle
import time
import heapq
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import numpy as np
import pcbnew
import layout
import pcbgen
import silk

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..'))
OX, OY = 40.0, 40.0
G = 0.25                       # grid, mm
CLR = 0.4                      # copper to copper, mm (board minimum is less)
EDGE = 0.8                     # copper to board edge
WIDTH = {'sig': 0.5, 'pwr': 1.2}   # 1.2 mm of 1 oz copper carries the 2 A peaks with little heating
VIA_D, VIA_DRILL = 1.2, 0.6
HOLE_GAP = 0.5                 # least wall between a via's hole and any other hole
POWER = layout.POWER
NEAR, NEAR_COST = 1.3, float(os.environ.get('NEAR', 3))   # a track this close (mm) to a ground pad costs this much a step:
                                                          # close tracks cut the pad's spokes to the ground copper
ACCESS = 6.0                   # patch holes stay this far from connectors, jumpers and trimmers
SCREW_R = 3.4                  # keep copper traces clear of the M3 screw heads
TOP_COST, VIA_COST = float(os.environ.get('TOP', 2.5)), float(os.environ.get('VIA', 40))   # in grid steps
PATCH = [(12, 4), (10, 4), (12, 3), (10, 3), (8, 3), (6, 3), (6, 2), (4, 2)]
mm, to_mm = pcbnew.FromMM, pcbnew.ToMM
B, F = 0, 1                    # layer index: bottom, top
LAYER = {B: pcbnew.B_Cu, F: pcbnew.F_Cu}


class Grid:
    def __init__(self, w, h):
        self.nx, self.ny = int(round(w / G)) + 1, int(round(h / G)) + 1
        self.occ = {c: [np.zeros((self.ny, self.nx), np.int32) for _ in (B, F)] for c in WIDTH}
        for c, tw in WIDTH.items():
            n = int(math.ceil((EDGE + tw / 2) / G))
            for a in self.occ[c]:
                a[:n, :] = a[-n:, :] = a[:, :n] = a[:, -n:] = -1
        self.holes = np.zeros((self.ny, self.nx), bool)     # too near a drilled hole for a via
        self.near = np.zeros((self.ny, self.nx), np.uint8)  # beside a ground pad: allowed, at a cost

    def _mark(self, a, ys, xs, mask, nid):
        sub = a[ys, xs]
        if nid < 0:
            sub[mask] = -1
        else:
            sub[mask & (sub != 0) & (sub != nid)] = -1
            sub[mask & (sub == 0)] = nid

    def rect(self, layers, x0, y0, x1, y1, nid):
        for c, tw in WIDTH.items():
            r = CLR + tw / 2
            i0, i1 = max(0, int(math.ceil((x0 - r) / G))), min(self.nx - 1, int(math.floor((x1 + r) / G)))
            j0, j1 = max(0, int(math.ceil((y0 - r) / G))), min(self.ny - 1, int(math.floor((y1 + r) / G)))
            if i1 < i0 or j1 < j0:
                continue
            ys, xs = slice(j0, j1 + 1), slice(i0, i1 + 1)
            mask = np.ones((j1 - j0 + 1, i1 - i0 + 1), bool)
            for l in layers:
                self._mark(self.occ[c][l], ys, xs, mask, nid)

    def disc(self, layers, x, y, rad, nid):
        for c, tw in WIDTH.items():
            r = rad + CLR + tw / 2
            i0, i1 = max(0, int(math.ceil((x - r) / G))), min(self.nx - 1, int(math.floor((x + r) / G)))
            j0, j1 = max(0, int(math.ceil((y - r) / G))), min(self.ny - 1, int(math.floor((y + r) / G)))
            if i1 < i0 or j1 < j0:
                continue
            yy, xx = np.mgrid[j0:j1 + 1, i0:i1 + 1]
            mask = (xx * G - x) ** 2 + (yy * G - y) ** 2 <= r * r
            for l in layers:
                self._mark(self.occ[c][l], slice(j0, j1 + 1), slice(i0, i1 + 1), mask, nid)

    def hole(self, x, y, drill):
        r = drill / 2 + VIA_DRILL / 2 + HOLE_GAP
        i0, i1 = max(0, int((x - r) / G)), min(self.nx - 1, int((x + r) / G) + 1)
        j0, j1 = max(0, int((y - r) / G)), min(self.ny - 1, int((y + r) / G) + 1)
        yy, xx = np.mgrid[j0:j1 + 1, i0:i1 + 1]
        self.holes[j0:j1 + 1, i0:i1 + 1] |= (xx * G - x) ** 2 + (yy * G - y) ** 2 <= r * r

    def copy(self):
        g = Grid.__new__(Grid)
        g.nx, g.ny = self.nx, self.ny
        g.occ = {c: [a.copy() for a in self.occ[c]] for c in self.occ}
        g.holes = self.holes.copy()
        g.near = self.near                 # never changes after the pads are marked
        return g


RIP_COST = 20.0                # in grid steps, for each cell of another net's track crossed when looking for blockers


def astar(grid, nid, cls, sources, target, allow_top, tl=(0, 1), over=None):
    """Cheapest path from any source cell (l, j, i) to the target (j, i) on a layer in tl.

    With over (the grid as routed so far) the search runs on grid, the fixed
    obstacles only, and may cross the tracks in over at a price: the path
    then shows which nets are in the way."""
    nx, ny = grid.nx, grid.ny
    ok = [((a == 0) | (a == nid)).tobytes() for a in grid.occ[cls]]
    via = (((grid.occ['pwr'][B] == 0) | (grid.occ['pwr'][B] == nid)) &
           ((grid.occ['pwr'][F] == 0) | (grid.occ['pwr'][F] == nid)) & ~grid.holes).tobytes()
    pen = [((a != 0) & (a != nid)).tobytes() for a in over.occ[cls]] if over else None
    near = grid.near.tobytes()
    tj, ti = target
    size = nx * ny
    best = {}
    heap = []
    for l, j, i in sources:
        if l == F and not allow_top:
            continue
        k = l * size + j * nx + i
        best[k] = 0.0
        heapq.heappush(heap, (max(abs(j - tj), abs(i - ti)), 0.0, k, -1))
    came = {}
    steps = ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
             (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142))
    done = set()
    while heap:
        f, g, k, prev = heapq.heappop(heap)
        if k in done:
            continue
        done.add(k)
        came[k] = prev
        l, rem = divmod(k, size)
        j, i = divmod(rem, nx)
        if j == tj and i == ti and l in tl:
            path = []
            while k != -1:
                l, rem = divmod(k, size)
                path.append((l,) + divmod(rem, nx))
                k = came[k]
            return path[::-1]
        mult = TOP_COST if l == F else 1.0
        okl = ok[l]
        penl = pen[l] if pen else None
        for dj, di, c in steps:
            j2, i2 = j + dj, i + di
            if not (0 <= j2 < ny and 0 <= i2 < nx):
                continue
            p = j2 * nx + i2
            if not okl[p] and not (j2 == tj and i2 == ti):
                continue
            k2 = l * size + p
            g2 = g + c * mult
            if near[p]:
                g2 += NEAR_COST
            if penl and penl[p]:
                g2 += RIP_COST
            if g2 < best.get(k2, 1e18):
                best[k2] = g2
                dy, dx = abs(j2 - tj), abs(i2 - ti)
                heapq.heappush(heap, (g2 + max(dy, dx) + 0.4142 * min(dy, dx), g2, k2, k))
        if allow_top and via[rem]:
            k2 = (1 - l) * size + rem
            g2 = g + VIA_COST
            if g2 < best.get(k2, 1e18):
                best[k2] = g2
                heapq.heappush(heap, (g2 + max(abs(j - tj), abs(i - ti)), g2, k2, k))
    return None


def replay(grid0, nets, routed):
    """The grid with these routed nets' tracks and vias marked on it."""
    grid = grid0.copy()
    for name, (es, vs) in routed.items():
        nid, cls, _ = nets[name]
        for l, e in es.items():
            for j, i in {c for pair in e for c in pair}:
                grid.disc((l,), i * G, j * G, WIDTH[cls] / 2, nid)
        for j, i in vs:
            grid.disc((B, F), i * G, j * G, VIA_D / 2, nid)
            grid.hole(i * G, j * G, VIA_DRILL)
    return grid


def blockers(grid0, grid, nets, name, tree, t, tl, routed):
    """Routed nets whose tracks stand between this net's tree and the pad t.

    Rip-up and reroute, after KiCadRoutingTools (see the top of this file)."""
    nid, cls, _ = nets[name]
    path = astar(grid0, nid, cls, tree, t, True, tl, over=grid)
    if not path:
        return []                                  # shut in by pads and fixed obstacles: nothing to rip up
    names = {nets[n][0]: n for n in routed}
    found = set()
    r = int(math.ceil((CLR + WIDTH['pwr']) / G))   # where two nets' clearances overlap the grid only says "taken"
    for k, (l, j, i) in enumerate(path):
        layers = (B, F) if k and path[k - 1][0] != l else (l,)
        for ll in layers:
            v = grid.occ['pwr' if len(layers) > 1 else cls][ll][j, i]
            if v == -1:
                near = grid.occ[cls][ll][max(0, j - r):j + r + 1, max(0, i - r):i + r + 1]
                found |= {names[x] for x in np.unique(near) if x in names and x != nid}
            elif v in names and v != nid:
                found.add(names[v])
    return sorted(found)


def route_all(grid0, nets, order, on, kept=None):
    """Route the nets in order on top of the kept ones. Returns (failed, routed):
    failed is [(net, pad cell)], routed is {net: ({layer: unit steps}, [via cells])}."""
    routed = dict(kept or {})
    grid = replay(grid0, nets, routed)
    queue = collections.deque(order)
    rips, budget, failed = collections.Counter(), 2 * len(nets) + 10, {}
    while queue:
        name = queue.popleft()
        nid, cls, pads = nets[name]
        tw = WIDTH[cls]
        tree = [(l, j, i) for (j, i) in pads[:1] for l in on[(name, (j, i))]]
        todo = list(pads[1:])
        es, vs, fl, rip = {}, [], [], None
        while todo:
            t = min(todo, key=lambda p: min((p[0] - s[1]) ** 2 + (p[1] - s[2]) ** 2 for s in tree))
            todo.remove(t)
            path = astar(grid, nid, cls, tree, t, True, on[(name, t)])
            if not path:
                if rips[name] < 3 and budget > 0:
                    rip = blockers(grid0, grid, nets, name, tree, t, on[(name, t)], routed)
                    if rip:
                        break
                fl.append(t)
                tree += [(l, t[0], t[1]) for l in on[(name, t)]]
                continue
            for a, b in zip(path, path[1:]):
                if a[0] != b[0]:
                    vs.append((a[1], a[2]))
                    grid.disc((B, F), a[2] * G, a[1] * G, VIA_D / 2, nid)
                    grid.hole(a[2] * G, a[1] * G, VIA_DRILL)
                else:
                    es.setdefault(a[0], set()).add((a[1:], b[1:]) if a[1:] < b[1:] else (b[1:], a[1:]))
            for l, j, i in path:
                grid.disc((l,), i * G, j * G, tw / 2, nid)
            tree += path + [(l, t[0], t[1]) for l in on[(name, t)]]      # a through-hole pad is on both layers
        if rip:                                    # clear the way, route this net, then the ones ripped up
            rips[name] += 1
            budget -= 1
            for other in rip:
                del routed[other]
                failed.pop(other, None)
            grid = replay(grid0, nets, routed)
            queue.extendleft(reversed([name] + rip))
            continue
        routed[name] = (es, vs)
        if fl:
            failed[name] = fl
    return [(n, t) for n in failed for t in failed[n]], routed


def score(res):
    """Fewest connections not made, then least copper (a via counts as 10 mm, top copper double)."""
    failed, routed = res
    steps = sum(len(e) for es, _ in routed.values() for e in es.values())
    top = sum(len(e) for es, _ in routed.values() for l, e in es.items() if l == F)
    vias = sum(len(vs) for _, vs in routed.values())
    return (len(failed), steps + 40 * vias + top), vias, steps, top


_JOB = {}


def _one(k):
    j = _JOB
    return route_all(j['grid'], j['nets'], j['orders'][k], j['on'], j['kept'])


def best_of(grid, nets, orders, on, kept=None, what=''):
    """Route every order, each in its own process, and keep the best."""
    # parallel tries: prompted by KiCadRoutingTools' attention to speed
    _JOB.update(grid=grid, nets=nets, orders=orders, on=on, kept=kept)
    n = max(1, min(len(orders), os.cpu_count() or 1, int(os.environ.get('JOBS', '64'))))
    if n > 1:
        with multiprocessing.get_context('fork').Pool(n) as pool:
            results = pool.map(_one, range(len(orders)))
    else:
        results = [_one(k) for k in range(len(orders))]
    best = None
    for k, res in enumerate(results):
        sc, vias, steps, top = score(res)
        print('%sorder %d: %d unrouted, %d vias, %.0f mm in all, %.0f mm on top' % (what, k, sc[0], vias, steps * G, top * G))
        if best is None or sc < best[0]:           # the earliest of equals, as when they ran one after another
            best = (sc, res)
    return best


def orders_for(nets, names, tries):
    def span(n):
        p = nets[n][2]
        return (max(a[0] for a in p) - min(a[0] for a in p)) + (max(a[1] for a in p) - min(a[1] for a in p))
    base = sorted(names, key=lambda n: (nets[n][1] != 'pwr', span(n)))
    orders = [base, sorted(names, key=span), sorted(names, key=lambda n: -span(n))]
    rnd = random.Random(1)
    for _ in range(tries):
        o = base[:]
        rnd.shuffle(o)
        orders.append(o)
    return [list(o) for o in dict.fromkeys(tuple(o) for o in orders)]


def still_legal(grid0, nets, name, es, vs):
    """Do a net's remembered tracks and vias clear today's pads and obstacles?"""
    nid, cls, pads = nets[name]
    own = set(pads)
    for l, e in es.items():
        a = grid0.occ[cls][l]
        for c in {c for pair in e for c in pair}:
            if c not in own and a[c] not in (0, nid):
                return False
    for c in vs:
        if grid0.holes[c] or any(grid0.occ['pwr'][l][c] not in (0, nid) for l in (B, F)):
            return False
    return True


def solve(name, grid, nets, on, centre):
    """The routing for this board: remembered, partly remembered, or from scratch.

    Keeping copper that is still good and routing only the rest follows
    KiCadRoutingTools' routing of chosen nets around protected tracks."""
    tries = int(os.environ.get('TRIES', '12'))
    h = hashlib.sha256(repr((G, CLR, EDGE, WIDTH, VIA_D, VIA_DRILL, HOLE_GAP, TOP_COST, VIA_COST, RIP_COST, tries)).encode())
    for c in sorted(grid.occ):
        for a in grid.occ[c]:
            h.update(a.tobytes())
    h.update(grid.holes.tobytes())
    h.update(grid.near.tobytes() + repr(NEAR_COST).encode())
    sig = {n: (nets[n][1], tuple((c, on[(n, c)], centre[(n, c)]) for c in nets[n][2])) for n in nets}
    h.update(repr((sorted(nets.items()), sorted(sig.items()))).encode())
    fp = h.hexdigest()
    store = os.path.join(HERE, '.route', name + '.pkl')
    old = None
    if os.path.exists(store) and not os.environ.get('FULL'):
        try:
            old = pickle.load(open(store, 'rb'))
        except Exception:
            old = None
    t0 = time.time()
    if old and old['fp'] == fp:
        res, how = old['res'], 'pads and obstacles unchanged: routing reused'
    else:
        res = None
        if old:
            kept = {n: old['res'][1][n] for n in nets
                    if n in old['res'][1] and old['sig'].get(n) == sig[n]
                    and n not in {f for f, _ in old['res'][0]} and still_legal(grid, nets, n, *old['res'][1][n])}
            rest = [n for n in nets if n not in kept]
            if kept:
                print('keeping %d nets, routing %d: %s' % (len(kept), len(rest), ' '.join(sorted(rest))))
                sc, res = best_of(grid, nets, orders_for(nets, rest, tries) if rest else [[]], on, kept, 'partial ')
                how = '%d nets kept, %d routed again' % (len(kept), len(rest))
                if sc[0]:
                    print('partial routing left %d connections unmade: routing from scratch' % sc[0])
                    res = None
        if res is None:
            sc, res = best_of(grid, nets, orders_for(nets, list(nets), tries), on)
            how = 'routed from scratch'
        os.makedirs(os.path.dirname(store), exist_ok=True)
        pickle.dump({'fp': fp, 'sig': sig, 'res': res}, open(store, 'wb'))
    print('%s (%.0f s)' % (how, time.time() - t0))
    return res


def drc(path):
    """KiCad's design rule check on the saved board: print the errors, by kind.

    KiCadRoutingTools ends its flow with a rule check; so does this."""
    rpt = os.path.join(tempfile.mkdtemp(), 'drc.rpt')
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--severity-all', '--refill-zones', '-o', rpt, path], capture_output=True)
    kinds, shown = collections.Counter(), []
    for blk in re.split(r'\n(?=\[)', open(rpt).read()):
        m = re.match(r'\[(\w+)\]', blk)
        if not m or '; error' not in blk:
            continue
        kinds[m.group(1)] += 1
        if 'HS' not in blk:                        # the heatsinks stand over their transistors by design
            shown.append(' | '.join(x.strip() for x in blk.split('\n')[:4]))
    print('design rule check: %s' % (', '.join('%d %s' % (v, k) for k, v in sorted(kinds.items())) or 'no errors'))
    for line in shown[:12]:
        print('  ' + line[:230])


def segments(edge_set):
    """Merge unit steps into straight segments, breaking at bends and junctions."""
    adj = {}
    for a, b in edge_set:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)

    def straight(n):
        if len(adj[n]) != 2:
            return False
        p, q = adj[n]
        return (p[0] - n[0], p[1] - n[1]) == (n[0] - q[0], n[1] - q[1])

    out, seen = [], set()
    for n in adj:
        if straight(n):
            continue
        for m in adj[n]:
            if (n, m) in seen:
                continue
            a, b = n, m
            seen.add((a, b))
            while straight(b):
                c = [x for x in adj[b] if x != a][0]
                a, b = b, c
            seen.add((b, a))
            out.append((n, b))
    return out


def stranded(path):
    """(reference, pad) of ground pads that kicad-cli's DRC reports as unconnected."""
    rpt = os.path.join(tempfile.mkdtemp(), 'drc.rpt')
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--severity-all', '-o', rpt, path], capture_output=True)
    out, blocks = set(), open(rpt).read().split('\n[')
    for blk in blocks:
        if blk.startswith('unconnected_items') or blk.startswith('[unconnected_items'):
            out |= {(r, n) for n, r in re.findall(r'PTH pad (\S+) \[GND\] of (\S+)', blk)}
    return out


def add_patch(board, k_patch, cols, rows, x0, y0, rails=None):
    """Spare plated holes on a 2.54 mm grid. rails maps a column to a net: those
    holes are square, tied to that net and labelled on both sides."""
    rails = rails or {}
    netinfo = board.GetNetInfo()
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference('PATCH%d' % (k_patch + 1))
    fp.SetValue('patch area')
    fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    fp.SetPosition(pcbnew.VECTOR2I(mm(OX + x0), mm(OY + y0)))
    fp.Reference().SetPosition(pcbnew.VECTOR2I(mm(OX + x0 + (cols - 1) * 1.27), mm(OY + y0 - 2.0)))
    fp.Reference().SetText('PATCH')
    fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.9), mm(0.9)))
    fp.Reference().SetTextThickness(mm(0.15))
    fp.Value().SetVisible(False)
    k = 0
    for r in range(rows):
        for c in range(cols):
            k += 1
            pad = pcbnew.PAD(fp)
            pad.SetNumber(str(k))
            pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
            pad.SetShape(pcbnew.F_Cu, pcbnew.PAD_SHAPE_RECT if c in rails else pcbnew.PAD_SHAPE_CIRCLE)
            pad.SetSize(pcbnew.F_Cu, pcbnew.VECTOR2I(mm(1.8), mm(1.8)))
            pad.SetDrillSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0)))
            pad.SetLayerSet(pad.PTHMask())
            pad.SetPosition(pcbnew.VECTOR2I(mm(OX + x0 + c * 2.54), mm(OY + y0 + r * 2.54)))
            if c in rails:
                pad.SetNet(netinfo.GetNetItem(rails[c]))
            fp.Add(pad)
    for c, net in rails.items():                   # rail names, reading up the board, on both sides
        for layer in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            t = pcbnew.PCB_TEXT(fp)
            t.SetText(net.lstrip('/'))
            t.SetLayer(layer)
            t.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
            t.SetTextThickness(mm(0.13))
            t.SetTextAngle(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
            t.SetMirrored(layer == pcbnew.B_SilkS)
            t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT if layer == pcbnew.B_SilkS else pcbnew.GR_TEXT_H_ALIGN_LEFT)
            t.SetPosition(pcbnew.VECTOR2I(mm(OX + x0 + c * 2.54), mm(OY + y0 - 1.5)))
            fp.Add(t)
    board.Add(fp)
    print('patch area: %d x %d holes at x %.1f, y %.1f%s' % (
        cols, rows, x0, y0, ', rails ' + ', '.join(sorted(set(rails.values()))) if rails else ''))


def main(name):
    # start from a fresh placement, so that a rerun never builds on old tracks
    spec = {'preamp': layout.PREAMP, 'poweramp': layout.POWERAMP}[name]
    path = pcbgen.build(spec)
    pcbgen.export_legend(name)
    board = pcbnew.LoadBoard(path)
    box = board.GetBoardEdgesBoundingBox()
    w, h = round(to_mm(box.GetWidth()), 1), round(to_mm(box.GetHeight()), 1)
    grid = Grid(w, h)
    rails = spec.get('patch_rails', [])
    for k_patch, (pc, pr, pxx, pyy) in enumerate(spec.get('patch', [])):
        add_patch(board, k_patch, pc, pr, pxx, pyy, rails[k_patch] if k_patch < len(rails) else None)

    ids, pads_of, centre, on = {}, {}, {}, {}
    lx, ly = spec['label_at']                     # the board title on the bottom silkscreen
    court, access = [], [(lx - 33, ly - 2, lx + 33, ly + 2)]
    # the panel switches, jacks, fuse and light hang over the front of the board
    px0 = {'preamp': layout.PRE_PX0, 'poweramp': layout.PA_PX0}[name]
    behind = {'SW1': (7, 14), 'SW2': (8, 24), 'F1': (8, 37), 'J7': (8, 15), 'D2': (4, 16), 'H1': (4, 17)}
    for ref, (px, pz) in layout.WIRED.items():          # half width, depth behind the panel
        hw, dep = behind[ref]
        access.append((px0 - px - hw, 0, px0 - px + hw, dep))
    for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):   # fixed order: same result every run
        fp.BuildCourtyardCaches()
        cb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        ref = fp.GetReference()
        if cb.GetWidth() > 0 and (ref[:2] in ('JP', 'RV') or (ref[0] == 'J' and ref[1:].isdigit())):
            # connectors, jumpers and trimmers need room for wires, fingers and a screwdriver
            m = ACCESS
            access.append((to_mm(cb.GetLeft()) - OX - m, to_mm(cb.GetTop()) - OY - m,
                           to_mm(cb.GetRight()) - OX + m, to_mm(cb.GetBottom()) - OY + m))
        if cb.GetWidth() > 0:
            court.append((to_mm(cb.GetLeft()) - OX, to_mm(cb.GetTop()) - OY,
                          to_mm(cb.GetRight()) - OX, to_mm(cb.GetBottom()) - OY))
        for pad in fp.Pads():
            n = pad.GetNetname()
            p = pad.GetPosition()
            x, y = to_mm(p.x) - OX, to_mm(p.y) - OY
            drill = to_mm(max(pad.GetDrillSize().x, pad.GetDrillSize().y))
            if drill > 0:
                grid.hole(x, y, drill)
            layers = tuple(l for l in (B, F) if pad.IsOnLayer(LAYER[l]))
            if not n and ref.startswith('PATCH'):  # blocked as a whole below
                continue
            if not n:                              # mounting holes and unused pads
                grid.disc((B, F), x, y, max(SCREW_R, to_mm(pad.GetBoundingBox().GetWidth()) / 2), -1)
                continue
            nid = ids.setdefault(n, len(ids) + 1)
            bb = pad.GetBoundingBox()
            if n == 'GND':
                grid.near[max(0, int((to_mm(bb.GetTop()) - OY - NEAR) / G)):int((to_mm(bb.GetBottom()) - OY + NEAR) / G) + 2,
                          max(0, int((to_mm(bb.GetLeft()) - OX - NEAR) / G)):int((to_mm(bb.GetRight()) - OX + NEAR) / G) + 2] = 1
            grid.rect(layers, to_mm(bb.GetLeft()) - OX, to_mm(bb.GetTop()) - OY,
                      to_mm(bb.GetRight()) - OX, to_mm(bb.GetBottom()) - OY, nid)
            cell = (int(round(y / G)), int(round(x / G)))
            pads_of.setdefault(n, []).append(cell)
            on[(n, cell)] = layers
            centre[(n, cell)] = (x, y)

    # no vias under the top silkscreen's names, arrows and box lines
    values = [f.Value() for f in board.GetFootprints() if f.Value().IsVisible() and f.Value().GetLayer() == pcbnew.F_SilkS]
    values += [g for f in board.GetFootprints() if f.GetReference().startswith('PATCH')
               for g in f.GraphicalItems() if g.GetClass() == 'PCB_TEXT']        # the patch areas' rail names
    for d in list(board.GetDrawings()) + values:   # and none under a value printed inside a part's outline
        if d.GetLayer() != pcbnew.F_SilkS:
            continue
        bb = d.GetBoundingBox()
        if d.GetClass() == 'PCB_SHAPE' and min(to_mm(bb.GetWidth()), to_mm(bb.GetHeight())) > 3.0:
            continue                                   # an outline such as the serial number box
        r = VIA_D / 2 + 0.5
        i0, i1 = max(0, int((to_mm(bb.GetLeft()) - OX - r) / G)), min(grid.nx - 1, int((to_mm(bb.GetRight()) - OX + r) / G) + 1)
        j0, j1 = max(0, int((to_mm(bb.GetTop()) - OY - r) / G)), min(grid.ny - 1, int((to_mm(bb.GetBottom()) - OY + r) / G) + 1)
        grid.holes[j0:j1 + 1, i0:i1 + 1] = True

    for k_patch, (pc, pr, pxx, pyy) in enumerate(spec.get('patch', [])):
        # keep tracks out of the spare holes; rail columns stay open so they can be reached
        rl = rails[k_patch] if k_patch < len(rails) else {}
        for c in range(pc):
            if c not in rl:
                grid.rect((B, F), pxx + c * 2.54 - 0.9, pyy - 0.9, pxx + c * 2.54 + 0.9, pyy + (pr - 1) * 2.54 + 0.9, -1)

    nets = {n: (ids[n], 'pwr' if n in POWER else 'sig', pads_of[n])
            for n in pads_of if n != 'GND' and len(pads_of[n]) > 1}

    failed, routed = solve(name, grid, nets, on, centre)
    edges = {(n, l): e for n, (es, _) in routed.items() for l, e in es.items()}
    vias = [(n, j, i) for n, (_, vs) in routed.items() for j, i in vs]
    grid = replay(grid, nets, routed)

    netinfo = board.GetNetInfo()

    def pt(j, i):
        return pcbnew.VECTOR2I(mm(OX + i * G), mm(OY + j * G))

    def track(n, l, a, b, wd):
        if a == b:
            return
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(a)
        t.SetEnd(b)
        t.SetWidth(mm(wd))
        t.SetLayer(LAYER[l])
        t.SetNet(netinfo.GetNetItem(n))
        board.Add(t)

    length = {B: 0.0, F: 0.0}
    for (n, l), es in edges.items():
        wd = WIDTH[nets[n][1]]
        for a, b in segments(es):
            track(n, l, pt(*a), pt(*b), wd)
            length[l] += math.hypot(a[0] - b[0], a[1] - b[1]) * G
        cells = {c for e in es for c in e}
        for cell in nets[n][2]:                    # stub from the grid to the true pad centre
            if cell in cells and l in on[(n, cell)]:
                x, y = centre[(n, cell)]
                track(n, l, pt(*cell), pcbnew.VECTOR2I(mm(OX + x), mm(OY + y)), wd)
    for n, j, i in vias:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pt(j, i))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetDrill(mm(VIA_DRILL))
        v.SetWidth(pcbnew.F_Cu, mm(VIA_D))
        v.SetNet(netinfo.GetNetItem(n))
        board.Add(v)

    # patch area: spare plated holes on a 2.54 mm grid in the largest free space
    free = (grid.occ['pwr'][B] == 0) & (grid.occ['pwr'][F] == 0)
    for x0, y0, x1, y1 in court + access + [tuple(v for p in z for v in p) for z in NOTES.get(name, [])]:
        free[max(0, int((y0 - 1) / G)):int((y1 + 1) / G) + 1, max(0, int((x0 - 1) / G)):int((x1 + 1) / G) + 1] = False
    step = int(round(2.54 / G))                    # 2.54 mm is not a whole number of cells: 10 cells = 2.5 mm
    fixed_patch_all = spec.get('patch', [])
    placed = fixed_patch_all[0] if fixed_patch_all else None
    for cols, rows in ([] if placed else PATCH):
        for j in range(8, grid.ny - 8, 2):
            for i in range(8, grid.nx - 8, 2):
                js = [int(round((j * G + r * 2.54) / G)) for r in range(rows)]
                is_ = [int(round((i * G + c * 2.54) / G)) for c in range(cols)]
                if js[-1] + 6 >= grid.ny or is_[-1] + 6 >= grid.nx:
                    continue
                if free[js[0] - 5:js[-1] + 6, is_[0] - 5:is_[-1] + 6].all():
                    placed = (cols, rows, i * G, j * G)
                    break
            if placed:
                break
        if placed:
            break
    if placed and not fixed_patch_all:
        add_patch(board, 0, *placed)
    if not placed:
        print('patch area: no free space found')

    pcbgen.tidy_silk(board)
    silk.declutter(board, numbers=True)   # both sides, now that the vias are known
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(path, board)

    # Ground pads that the traces have fenced off from both ground zones get
    # a trace to the nearest ground pad that is connected.
    gid, gpads = ids['GND'], pads_of['GND']
    for _ in range(4):
        cut = stranded(path)
        if not cut:
            break
        bad = set()
        for ref, num in cut:
            p = board.FindFootprintByReference(ref).FindPadByNumber(num).GetPosition()
            bad.add((int(round((to_mm(p.y) - OY) / G)), int(round((to_mm(p.x) - OX) / G))))
        for cell in sorted(bad):
            good = sorted((c for c in gpads if c not in bad),
                          key=lambda c: (c[0] - cell[0]) ** 2 + (c[1] - cell[1]) ** 2)
            for cls in ('pwr', 'sig'):
                route = None
                for tgt in good[:6]:
                    route = astar(grid, gid, cls, [(l,) + cell for l in on[('GND', cell)]], tgt, True, on[('GND', tgt)])
                    if route:
                        break
                if route:
                    break
            if not route:
                print('  GROUND PAD NOT CONNECTED at x %.1f, y %.1f' % (cell[1] * G, cell[0] * G))
                continue
            wd = WIDTH[cls]
            es = {}
            for a, b in zip(route, route[1:]):
                if a[0] != b[0]:
                    grid.disc((B, F), a[2] * G, a[1] * G, VIA_D / 2, gid)
                    grid.hole(a[2] * G, a[1] * G, VIA_DRILL)
                    v = pcbnew.PCB_VIA(board)
                    v.SetPosition(pt(a[1], a[2]))
                    v.SetViaType(pcbnew.VIATYPE_THROUGH)
                    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                    v.SetDrill(mm(VIA_DRILL))
                    v.SetWidth(pcbnew.F_Cu, mm(VIA_D))
                    v.SetNet(netinfo.GetNetItem('GND'))
                    board.Add(v)
                else:
                    es.setdefault(a[0], set()).add((a[1:], b[1:]))
            for l, j, i in route:
                grid.disc((l,), i * G, j * G, wd / 2, gid)
            for l, e in es.items():
                for a, b in segments(e):
                    track('GND', l, pt(*a), pt(*b), wd)
            for end in (route[0], route[-1]):
                x, y = centre[('GND', end[1:])]
                track('GND', end[0], pt(*end[1:]), pcbnew.VECTOR2I(mm(OX + x), mm(OY + y)), wd)
            print('  ground link added (%s, %.0f mm) for the pad at x %.1f, y %.1f' % (
                cls, len(route) * G, cell[1] * G, cell[0] * G))
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        pcbnew.SaveBoard(path, board)
    if silk.declutter(board, quiet=True) is not None:      # again: ground links may have added vias
        pcbnew.SaveBoard(path, board)
    print('%s: %d nets, %.0f mm on the bottom, %.0f mm on top, %d vias, %d connections not made' % (
        name, len(nets), length[B], length[F], len(vias), len(failed)))
    for n, t in failed:
        print('  NOT ROUTED: %s to the pad at x %.1f, y %.1f' % (n, t[1] * G, t[0] * G))
    # A ground pad that the tracks have still left short of spokes is joined to the
    # ground copper solidly instead (more heat to solder, no thin neck).
    rpt = os.path.join(tempfile.mkdtemp(), 'drc.rpt')
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--severity-all', '--refill-zones', '-o', rpt, path], capture_output=True)
    short = set()
    for blk in open(rpt).read().split('\n['):
        if blk.startswith('starved_thermal'):
            short |= {(r, num) for num, r in re.findall(r'PTH pad (\S+) \[GND\] of (\S+)', blk)}
    for ref, num in sorted(short):
        for f in board.GetFootprints():
            if f.GetReference() == ref:
                for pad in f.Pads():
                    if pad.GetNumber() == num and pad.GetNetname() == 'GND':
                        pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    if short:
        print('solid ground join, for want of spokes: %s' % ' '.join(sorted({'%s.%s' % x for x in short})))
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        pcbnew.SaveBoard(path, board)
    drc(path)


def fab(name):
    """Gerber and drill files, zipped, in kicad/fab/ (OSH Park also takes the board file)."""
    out = os.path.join(OUT, 'fab', name)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    pcb = os.path.join(OUT, name + '.kicad_pcb')
    subprocess.run(['kicad-cli', 'pcb', 'export', 'gerbers', '--layers',
                    'F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts', '-o', out + '/', pcb],
                   check=True, capture_output=True)
    subprocess.run(['kicad-cli', 'pcb', 'export', 'drill', '--format', 'excellon',
                    '--excellon-separate-th', '-o', out + '/', pcb], check=True, capture_output=True)
    shutil.make_archive(out, 'zip', out)
    print('wrote', out + '.zip', 'with', len(os.listdir(out)), 'files')


# areas besides part courtyards that the patch holes must stay out of (board mm)
NOTES = {}

if __name__ == '__main__':
    board_name = sys.argv[1] if len(sys.argv) > 1 else 'poweramp'
    if len(sys.argv) > 2 and sys.argv[2] == 'silk':     # redo the labels on the routed board
        p = os.path.join(OUT, board_name + '.kicad_pcb')
        b = pcbnew.LoadBoard(p)
        spec = {'preamp': layout.PREAMP, 'poweramp': layout.POWERAMP}[board_name]
        if not any(d.GetLayer() == pcbnew.F_SilkS and getattr(d, 'GetText', lambda: '')() in spec.get('terminals', {}).values()
                   for d in b.GetDrawings()):
            pcbgen.terminal_labels(b, spec)       # boards routed before these labels existed
        pcbgen.tidy_silk(b)
        pcbnew.SaveBoard(p, b)
    else:
        main(board_name)
    pcbgen.export_legend(board_name)      # from the finished board, so it shows the final labels
    fab(board_name)

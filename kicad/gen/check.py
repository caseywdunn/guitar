"""Compare the KiCad schematics with the simulation netlists.

Run from this directory:  python3 check.py
Exports each board's KiCad netlist with kicad-cli, then checks that every net joins the
same element terminals as sim/preamp/preamp.cir and sim/poweramp/poweramp.cir. Parts are
matched through their hidden SimRef field. Parts with no SimRef are handled
as follows: trimmers are treated as a short (they sit in series with a fixed
resistor that the simulation lumps into one value), jumpers are treated as
fitted, and everything else
(bright switch and its capacitor, connectors, the supply regulators and the
power entry parts) is left out.
"""
import os
import subprocess
import sys
import tempfile
import sexpr
from sexpr import find

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', '..', 'sim')
BOARDS = {'preamp': 'preamp/preamp.cir', 'poweramp': 'poweramp/poweramp.cir'}
ROLES = {'J': 'DGS', 'Q': 'CBE'}


def sim_nets(path):
    nets = {}
    for line in open(path):
        if line.startswith('.control'):
            break
        f = line.split()
        if not f or f[0][0] in '*.+':
            continue
        kind = f[0][0].upper()
        if kind in 'RC':
            terms = [(f[0], n) for n in f[1:3]]
        elif kind in ROLES:
            terms = [(f[0] + '.' + r, n) for r, n in zip(ROLES[kind], f[1:4])]
        elif kind == 'D':
            terms = [(f[0] + '.' + r, n) for r, n in zip('AK', f[1:3])]
        else:
            continue
        for t, n in terms:
            nets.setdefault(n, []).append(t)
    return [frozenset(v) for v in nets.values()], {t for v in nets.values() for t in v}


def kicad_nets(board):
    out = os.path.join(tempfile.mkdtemp(), 'amp.net')
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format',
                    'kicadsexpr', '-o', out,
                    os.path.join(HERE, '..', board + '.kicad_sch')], check=True,
                   capture_output=True)
    doc = sexpr.parse(open(out).read())
    comps = {}
    for c in find(find(doc, 'components')[0], 'comp'):
        ref = find(c, 'ref')[0][1]
        props = {p[1][1]: p[2][1] for p in find(c, 'property')
                 if len(p) > 2 and len(p[2]) > 1}
        fields = find(c, 'fields')
        if fields:
            for fl in find(fields[0], 'field'):
                if len(fl) > 2:
                    props[fl[1][1]] = fl[2]
        comps[ref] = (board, props.get('SimRef'))
    nets = []
    for n in find(find(doc, 'nets')[0], 'net'):
        nodes = []
        for nd in find(n, 'node'):
            fn = find(nd, 'pinfunction')
            nodes.append((find(nd, 'ref')[0][1], find(nd, 'pin')[0][1],
                          fn[0][1] if fn else ''))
        nets.append((find(n, 'name')[0][1], nodes))
    return comps, nets


def terminals(ref, pin, func, simref):
    names = simref.split(',')
    if ref.startswith('RV'):
        if len(names) == 2:
            return {'1': [names[0]], '2': names, '3': [names[1]]}[pin]
        return names
    if ref.startswith('Q'):
        return [names[0] + '.' + func.split('_')[0]]
    if ref.startswith('D'):
        return [names[0] + '.' + func.split('_')[0]]
    return names


def main():
    bad = 0
    for sheet, cir in BOARDS.items():
        comps, nets = kicad_nets(sheet)
        want, simterms = sim_nets(os.path.join(SIM, cir))
        # union-find over KiCad nets, to merge across series trimmers
        parent = {}

        def root(a):
            while parent.get(a, a) != a:
                a = parent[a]
            return a

        got = {}
        for name, nodes in nets:
            for ref, pin, func in nodes:
                csheet, simref = comps[ref]
                if csheet != sheet:
                    continue
                if simref:
                    got.setdefault(name, set()).update(terminals(ref, pin, func, simref))
        for ref, (csheet, simref) in comps.items():
            if csheet == sheet and not simref and ref.startswith(('RV', 'JP')):
                mine = [name for name, nodes in nets
                        if any(r == ref for r, _, _ in nodes)]
                for other in mine[1:]:
                    parent[root(other)] = root(mine[0])
        merged = {}
        for name, terms in got.items():
            merged.setdefault(root(name), set()).update(terms)
        have = {frozenset(v) for v in merged.values()}
        kterms = {t for v in have for t in v}
        want = {frozenset(t for t in n if t in kterms) for n in want}
        want.discard(frozenset())
        only_sim = sorted({t.split('.')[0] for t in simterms - kterms})
        print('%s against %s' % (sheet, cir))
        print('  simulation-only elements (stand-in loads):', ', '.join(only_sim) or 'none')
        extra = sorted(r for r, (s, sr) in comps.items() if s == sheet and not sr)
        print('  schematic-only parts:', ', '.join(extra) or 'none')
        if have == want:
            print('  %d nets match' % len(have))
        else:
            bad += 1
            for n in sorted(have - want, key=sorted):
                print('  schematic net not in simulation:', sorted(n))
            for n in sorted(want - have, key=sorted):
                print('  simulation net not in schematic:', sorted(n))
    return bad


if __name__ == '__main__':
    sys.exit(main())

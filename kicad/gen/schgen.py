"""Small library for writing KiCad schematic files from a placement script.

Coordinates passed to Sheet methods are in grid units of 2.54 mm (100 mil),
x to the right and y downward, as on the KiCad canvas.
"""
import math
import uuid
import sexpr
from sexpr import Sym, find

LIBDIR = '/usr/share/kicad/symbols/'
G = 2.54
HIDE = [Sym('hide'), Sym('yes')]
NS = uuid.UUID('6d3f2a50-9c1e-4f5b-8a55-0d6a1c7b2e11')
_libs = {}


def uid(*key):
    """Stable uuid so regenerating does not churn the files."""
    return str(uuid.uuid5(NS, '/'.join(str(k) for k in key)))


def _lib(name):
    if name not in _libs:
        _libs[name] = sexpr.parse(open(LIBDIR + name + '.kicad_sym').read())
    return _libs[name]


def _raw(lib, name):
    for s in find(_lib(lib), 'symbol'):
        if s[1] == name:
            return s
    raise KeyError(lib + ':' + name)


def lib_symbol(lib_id):
    """Return the flattened library symbol, named Lib:Name, ready to embed."""
    lib, name = lib_id.split(':')
    s = _raw(lib, name)
    ext = find(s, 'extends')
    if ext:
        parent = _raw(lib, ext[0][1])
        pname = ext[0][1]
        out = [Sym('symbol'), lib_id]
        for item in parent[2:]:
            if isinstance(item, list) and item[0] == 'property':
                continue
            if isinstance(item, list) and item[0] == 'symbol':
                item = [item[0], name + item[1][len(pname):]] + item[2:]
            out.append(item)
        # properties: the parent's, overridden by the child's, then the
        # child's own extras; they go right after the flags
        child = {p[1]: p for p in find(s, 'property')}
        props = [child.pop(p[1], p) for p in find(parent, 'property')]
        props += list(child.values())
        idx = next(i for i, it in enumerate(out)
                   if isinstance(it, list) and it[0] == 'symbol')
        out[idx:idx] = props
        return out
    return [Sym('symbol'), lib_id] + s[2:]


def lib_pins(lib_id):
    """{number: (x, y)} in library coordinates (y up), unit 1."""
    lib, name = lib_id.split(':')
    s = _raw(lib, name)
    ext = find(s, 'extends')
    if ext:
        s = _raw(lib, ext[0][1])
    pins = {}
    for u in find(s, 'symbol'):
        for p in find(u, 'pin'):
            at = find(p, 'at')[0]
            pins[find(p, 'number')[0][1]] = (float(at[1]), float(at[2]))
    return pins


def lib_prop_at(lib_id, prop):
    lib, name = lib_id.split(':')
    for p in find(_raw(lib, name), 'property'):
        if p[1] == prop:
            at = find(p, 'at')[0]
            return float(at[1]), float(at[2])
    return 0.0, 0.0


def _xf(px, py, rot, mirror):
    """Library point (y up) to canvas offset (y down)."""
    x, y = px, -py
    if mirror == 'x':
        y = -y
    elif mirror == 'y':
        x = -x
    a = math.radians(rot)
    c, s = round(math.cos(a)), round(math.sin(a))
    return x * c + y * s, -x * s + y * c


def _font(justify=None, size=1.27):
    e = [Sym('effects'), [Sym('font'), [Sym('size'), size, size]]]
    if justify:
        e.append([Sym('justify')] + [Sym(j) for j in justify.split()])
    return e


class Part:
    def __init__(self, sheet, ref, lib_id, value, x, y, rot, mirror, simref):
        self.sheet, self.ref, self.lib_id, self.value = sheet, ref, lib_id, value
        self.x, self.y, self.rot, self.mirror = x * G, y * G, rot, mirror
        self.simref = simref
        self.pins = lib_pins(lib_id)
        self.ref_at = None
        self.val_at = None
        self.footprint = ''
        self.on_board = True   # False for panel parts wired to the board
        self.dnp = False       # True for an alternate that is normally left off
        self.fields = {}   # extra hidden fields, e.g. Spec, Manufacturer, MPN

    def pin(self, n):
        """Canvas position of a pin, in grid units."""
        px, py = self.pins[str(n)]
        dx, dy = _xf(px, py, self.rot, self.mirror)
        return (round((self.x + dx) / G, 4), round((self.y + dy) / G, 4))


class Sheet:
    def __init__(self, project, name, title, paper='A3', path=None, uuid_=None):
        self.project, self.name, self.title, self.paper = project, name, title, paper
        self.uuid = uuid_ or uid(project, name)
        self.path = path or ('/' + self.uuid)
        self.parts, self.wires, self.labels, self.glabels = [], [], [], []
        self.texts, self.sheets, self.noconn = [], [], []
        self.npwr = 0
        self.rev = '0.1'
        self.dy = 0   # whole-sheet vertical shift, grid units, applied on output
        self.date = ''

    # ---- placement -------------------------------------------------
    def part(self, ref, lib_id, value, x, y, rot=0, mirror=None, simref=None):
        p = Part(self, ref, lib_id, value, x, y, rot, mirror, simref)
        self.parts.append(p)
        return p

    def power(self, name, pt, rot=0):
        self.npwr += 1
        ref = '#PWR%s%02d' % (self.name[:2].upper(), self.npwr)
        if name == 'PWR_FLAG':
            ref = '#FLG%s%02d' % (self.name[:2].upper(), self.npwr)
        return self.part(ref, 'power:' + name, name, pt[0], pt[1], rot)

    def wire(self, *pts):
        """Polyline through the given points; each leg must be axis-aligned."""
        for a, b in zip(pts, pts[1:]):
            if a == b:
                continue
            assert a[0] == b[0] or a[1] == b[1], ('diagonal wire', a, b)
            self.wires.append((tuple(a), tuple(b)))

    def hv(self, a, b):
        self.wire(a, (b[0], a[1]), b)

    def vh(self, a, b):
        self.wire(a, (a[0], b[1]), b)

    def label(self, name, pt, rot=0, justify='left bottom'):
        self.labels.append((name, pt, rot, justify))

    def glabel(self, name, pt, shape='input', rot=0):
        self.glabels.append((name, pt, shape, rot))

    def text(self, s, pt, size=1.27):
        self.texts.append((s, pt, size))

    def subsheet(self, sub, x, y, w, h, page):
        self.sheets.append((sub, x, y, w, h, page))

    # ---- checks ----------------------------------------------------
    def _on_interior(self, p, w):
        (x1, y1), (x2, y2) = w
        if x1 == x2 == p[0]:
            return min(y1, y2) < p[1] < max(y1, y2)
        if y1 == y2 == p[1]:
            return min(x1, x2) < p[0] < max(x1, x2)
        return False

    def junctions(self):
        ends = {}
        for a, b in self.wires:
            ends[a] = ends.get(a, 0) + 1
            ends[b] = ends.get(b, 0) + 1
        pinpts = {}
        for p in self.parts:
            for n in p.pins:
                pt = p.pin(n)
                pinpts.setdefault(pt, []).append(p.ref + '.' + n)
        out = []
        for pt in set(ends) | set(pinpts):
            deg = ends.get(pt, 0) + len(pinpts.get(pt, []))
            inside = [w for w in self.wires if self._on_interior(pt, w)]
            if inside:
                deg += 2
            if deg >= 3:
                out.append(pt)
        return sorted(out)

    def check(self):
        """Report pins left dangling and pins touched mid-wire."""
        msgs = []
        ends = set()
        for a, b in self.wires:
            ends.add(a)
            ends.add(b)
        lab = {tuple(l[1]) for l in self.labels} | {tuple(l[1]) for l in self.glabels}
        allpins = {}
        for p in self.parts:
            for n in p.pins:
                allpins.setdefault(p.pin(n), []).append(p.ref + '.' + n)
        for pt, who in allpins.items():
            touched = pt in ends or pt in lab or len(who) > 1 or \
                any(self._on_interior(pt, w) for w in self.wires)
            if not touched:
                msgs.append('dangling pin %s at %s' % (who, pt))
        for a, b in self.wires:
            for c, d in self.wires:
                if (a, b) < (c, d) and self._overlap((a, b), (c, d)):
                    msgs.append('overlapping wires %s %s' % ((a, b), (c, d)))
        return msgs

    @staticmethod
    def _overlap(w1, w2):
        (a, b), (c, d) = w1, w2
        if a[0] == b[0] == c[0] == d[0]:
            lo1, hi1 = sorted((a[1], b[1]))
            lo2, hi2 = sorted((c[1], d[1]))
            return max(lo1, lo2) < min(hi1, hi2)
        if a[1] == b[1] == c[1] == d[1]:
            lo1, hi1 = sorted((a[0], b[0]))
            lo2, hi2 = sorted((c[0], d[0]))
            return max(lo1, lo2) < min(hi1, hi2)
        return False

    # ---- output ----------------------------------------------------
    def _fields(self, p):
        """Reference and Value positions (mm) and justification."""
        kind = p.lib_id
        x, y = p.x, p.y
        horiz = p.rot in (90, 270)
        ang = 90 if horiz else 0   # KiCad adds the symbol rotation to this
        if kind.startswith('power:'):
            dx, dy = _xf(*lib_prop_at(kind, 'Value'), p.rot, p.mirror)
            return None, (x + dx, y + dy, 0, None)
        if p.ref_at or p.val_at:
            r = p.ref_at
            v = p.val_at
            return ((x + r[0] * G, y + r[1] * G, ang, r[2]),
                    (x + v[0] * G, y + v[1] * G, ang, v[2]))
        if kind in ('Device:R', 'Device:C', 'Device:C_Polarized'):
            off = 2.3 if kind == 'Device:R' else 3.3
            if horiz:
                return (x, y - off - 0.4, ang, None), (x, y + off + 0.4, ang, None)
            return (x + off, y - 1.27, ang, 'left'), (x + off, y + 1.27, ang, 'left')
        if 'Potentiometer' in kind:
            return (x - 2.6, y - 1.27, ang, 'right'), (x - 2.6, y + 1.27, ang, 'right')
        if kind.startswith('Transistor') or 'FET' in kind:
            return (x + 5.3, y - 1.27, ang, 'left'), (x + 5.3, y + 1.27, ang, 'left')
        return (x, y - 6.0, ang, None), (x, y + 6.0, ang, None)

    def _symbol(self, p):
        s = [Sym('symbol'), [Sym('lib_id'), p.lib_id],
             [Sym('at'), p.x, p.y, p.rot]]
        if p.mirror:
            s.append([Sym('mirror'), Sym(p.mirror)])
        s += [[Sym('unit'), 1], [Sym('exclude_from_sim'), Sym('no')],
              [Sym('in_bom'), Sym('yes')],
              [Sym('on_board'), Sym('yes' if p.on_board else 'no')],
              [Sym('dnp'), Sym('yes' if p.dnp else 'no')],
              [Sym('uuid'), uid(self.path, p.ref)]]
        r, v = self._fields(p)
        power = p.lib_id.startswith('power:')
        if r is None:
            r = (p.x, p.y, 0, None)
        refp = [Sym('property'), 'Reference', p.ref, [Sym('at'), r[0], r[1], r[2]]]
        if power:
            refp.append(HIDE)
        s.append(refp + [_font(justify=r[3])])
        s.append([Sym('property'), 'Value', p.value,
                  [Sym('at'), v[0], v[1], v[2]], _font(justify=v[3])])
        s.append([Sym('property'), 'Footprint', p.footprint,
                  [Sym('at'), p.x, p.y, 0], HIDE, _font()])
        s.append([Sym('property'), 'Datasheet', '',
                  [Sym('at'), p.x, p.y, 0], HIDE, _font()])
        if p.simref:
            s.append([Sym('property'), 'SimRef', p.simref,
                      [Sym('at'), p.x, p.y, 0], HIDE, _font()])
        for k, v in p.fields.items():
            s.append([Sym('property'), k, v,
                      [Sym('at'), p.x, p.y, 0], HIDE, _font()])
        for n in p.pins:
            s.append([Sym('pin'), n, [Sym('uuid'), uid(self.path, p.ref, 'pin', n)]])
        s.append([Sym('instances'), [Sym('project'), self.project,
                 [Sym('path'), self.path, [Sym('reference'), p.ref],
                  [Sym('unit'), 1]]]])
        return s

    def sexpr(self):
        self._junctions = self.junctions()   # before the shift moves the parts
        for p in self.parts:
            p.y += self.dy * G
        try:
            return self._sexpr()
        finally:
            for p in self.parts:
                p.y -= self.dy * G

    def _sexpr(self):
        mm = lambda pt: (round(pt[0] * G, 4), round((pt[1] + self.dy) * G, 4))
        doc = [Sym('kicad_sch'), [Sym('version'), 20260306],
               [Sym('generator'), 'eeschema'], [Sym('generator_version'), '10.0'],
               [Sym('uuid'), self.uuid], [Sym('paper'), self.paper],
               [Sym('title_block'), [Sym('title'), self.title],
                [Sym('date'), self.date], [Sym('rev'), self.rev]]]
        libs = [Sym('lib_symbols')]
        for lid in sorted({p.lib_id for p in self.parts}):
            libs.append(lib_symbol(lid))
        doc.append(libs)
        for pt in self._junctions:
            x, y = mm(pt)
            doc.append([Sym('junction'), [Sym('at'), x, y], [Sym('diameter'), 0],
                        [Sym('color'), 0, 0, 0, 0],
                        [Sym('uuid'), uid(self.path, 'j', pt)]])
        for i, (a, b) in enumerate(self.wires):
            doc.append([Sym('wire'), [Sym('pts'), [Sym('xy')] + list(mm(a)),
                        [Sym('xy')] + list(mm(b))],
                        [Sym('stroke'), [Sym('width'), 0], [Sym('type'), Sym('default')]],
                        [Sym('uuid'), uid(self.path, 'w', i, a, b)]])
        for s, pt, size in self.texts:
            x, y = mm(pt)
            doc.append([Sym('text'), s, [Sym('exclude_from_sim'), Sym('no')],
                        [Sym('at'), x, y, 0], _font(justify='left bottom', size=size),
                        [Sym('uuid'), uid(self.path, 't', s, pt)]])
        for name, pt, rot, justify in self.labels:
            x, y = mm(pt)
            doc.append([Sym('label'), name, [Sym('at'), x, y, rot],
                        _font(justify=justify),
                        [Sym('uuid'), uid(self.path, 'l', name, pt)]])
        for name, pt, shape, rot in self.glabels:
            x, y = mm(pt)
            just = 'right' if rot == 180 else 'left'
            doc.append([Sym('global_label'), name, [Sym('shape'), Sym(shape)],
                        [Sym('at'), x, y, rot], _font(justify=just),
                        [Sym('uuid'), uid(self.path, 'g', name, pt)]])
        for p in self.parts:
            doc.append(self._symbol(p))
        for sub, x, y, w, h, page in self.sheets:
            doc.append([Sym('sheet'), [Sym('at'), x * G, y * G],
                        [Sym('size'), w * G, h * G],
                        [Sym('exclude_from_sim'), Sym('no')], [Sym('in_bom'), Sym('yes')],
                        [Sym('on_board'), Sym('yes')], [Sym('dnp'), Sym('no')],
                        [Sym('stroke'), [Sym('width'), 0.1524], [Sym('type'), Sym('solid')]],
                        [Sym('fill'), [Sym('color'), 0, 0, 0, 0.0]],
                        [Sym('uuid'), sub.uuid],
                        [Sym('property'), 'Sheetname', sub.title,
                         [Sym('at'), x * G, y * G - 0.7, 0], _font(justify='left bottom')],
                        [Sym('property'), 'Sheetfile', sub.name + '.kicad_sch',
                         [Sym('at'), x * G, (y + h) * G + 0.6, 0],
                         _font(justify='left top')],
                        [Sym('instances'), [Sym('project'), self.project,
                         [Sym('path'), self.path, [Sym('page'), str(page)]]]]])
        if self.path == '/' + self.uuid:
            doc.append([Sym('sheet_instances'), [Sym('path'), '/', [Sym('page'), '1']]])
        doc.append([Sym('embedded_fonts'), Sym('no')])
        return doc

    def write(self, directory):
        path = '%s/%s.kicad_sch' % (directory, self.name)
        open(path, 'w').write(sexpr.dump(self.sexpr()) + '\n')
        return path

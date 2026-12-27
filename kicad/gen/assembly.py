"""Render the assembled panel: panel, both boards and the panel hardware.

Run with the system Python:  /usr/bin/python3 assembly.py
Writes simple block models for the parts KiCad has no 3D model for
(kicad/3d/*.wrl), exports each board as VRML, builds a throwaway "board"
that is the panel with everything attached, and renders it to
kicad/render/. The models are for checking fit and appearance only.
"""
import math
import os
import subprocess
import sys
import tempfile
import pcbnew
import layout as L

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..'))
M3D = os.path.join(OUT, '3d')
REND = os.path.join(OUT, 'render')
mm = pcbnew.FromMM
QUALITY = os.environ.get('QUALITY', 'high')
PLY = (0.80, 0.66, 0.44)
BLACK, STEEL, BLUE, GREY, RED, CREAM = ((0.08, 0.08, 0.08), (0.75, 0.75, 0.78),
                                         (0.1, 0.25, 0.6), (0.35, 0.35, 0.35),
                                         (0.7, 0.1, 0.1), (0.9, 0.88, 0.8))


class Mesh:
    """Collects boxes and cylinders, writes VRML IndexedFaceSets (mm)."""
    def __init__(self):
        self.shapes = []

    def _add(self, pts, faces, color):
        self.shapes.append((pts, faces, color))

    def box(self, lo, hi, color):
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        p = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        self._add(p, f, color)

    def prism(self, a, b, color):
        """Convex outline a (3D points) joined to its copy b."""
        n = len(a)
        f = [tuple(range(n)), tuple(range(n, 2 * n))]
        f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        self._add(list(a) + list(b), f, color)

    def cyl(self, axis, start, length, d, color, n=28):
        """Cylinder of diameter d from `start` along axis 'x', 'y' or 'z'."""
        r = d / 2.0
        p = []
        for k in (0, 1):
            for i in range(n):
                a = 2 * math.pi * i / n
                u, v, w = r * math.cos(a), r * math.sin(a), k * length
                q = {'z': (u, v, w), 'y': (u, w, v), 'x': (w, u, v)}[axis]
                p.append(tuple(s + t for s, t in zip(start, q)))
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        f += [tuple(range(n)), tuple(range(n, 2 * n))]
        self._add(p, f, color)

    def write(self, path):
        out = ['#VRML V2.0 utf8']
        for pts, faces, c in self.shapes:
            out.append('Shape { appearance Appearance { material Material { '
                       'diffuseColor %g %g %g specularColor 0.2 0.2 0.2 shininess 0.3 } }\n'
                       ' geometry IndexedFaceSet { solid FALSE coord Coordinate { point [ %s ] }\n'
                       '  coordIndex [ %s ] } }' % (
                           c + (', '.join('%.3f %.3f %.3f' % q for q in pts),
                                ' '.join(' '.join(map(str, f)) + ' -1' for f in faces))))
        open(path, 'w').write('\n'.join(out) + '\n')
        return path


def part_models():
    """Footprint models: x right, y toward the panel, z up from the board."""
    os.makedirs(M3D, exist_ok=True)
    m = Mesh()                                 # PTD901, origin on pin 2
    m.box((-4.75, -2.05, 0.3), (4.75, 5.0, 11.5), GREY)
    m.cyl('y', (0, 5.0, L.POT_AXIS), 7.0, 7.0, STEEL)
    m.cyl('y', (0, 12.0, L.POT_AXIS), 13.0, 6.0, STEEL)
    for x in (-2.5, 0, 2.5):
        m.box((x - 0.35, -0.15, -3.5), (x + 0.35, 0.15, 0.3), STEEL)
    m.write(os.path.join(M3D, 'ptd901.wrl'))
    m = Mesh()                                 # NMJ4HCD2, origin on pad T, axis along x
    m.box((-3.91, -17.215, 0), (16.7, 0.985, 15.67), BLACK)
    m.cyl('x', (16.7, -L.JACK_AXIS_OFFSET, L.JACK_AXIS), 3.0, 11.0, BLACK)
    m.write(os.path.join(M3D, 'nmj4hcd2.wrl'))
    m = Mesh()                                 # Aavid 529802, 38.1 mm: web and finned sides (simplified)
    m.box((-8.5, -0.785, 0), (8.5, 0.785, 38.1), BLACK)
    for sx in (-1, 1):
        m.box((sx * 8.4, -1.5, 0), (sx * 20.9, 1.5, 38.1), BLACK)
        for fx in (8.4, 12.0, 16.0, 19.9):
            x0, x1 = sorted((sx * fx, sx * (fx + 1.0)))
            m.box((x0, -12.5, 0), (x1, 12.5, 38.1), BLACK)
    m.write(os.path.join(M3D, 'sk129.wrl'))


def add_model(fp, path, offset=(0, 0, 0), rot=(0, 0, 0), s=1 / 2.54):
    md = pcbnew.FP_3DMODEL()
    md.m_Filename = path
    # KiCad reads VRML units as 0.1 inch; s converts files written in mm
    md.m_Scale = pcbnew.VECTOR3D(s, s, s)
    md.m_Offset = pcbnew.VECTOR3D(*offset)
    md.m_Rotation = pcbnew.VECTOR3D(*rot)
    fp.Models().push_back(md)


def board_vrml(name, tmp):
    out = os.path.join(tmp, name + '.wrl')
    subprocess.run(['kicad-cli', 'pcb', 'export', 'vrml', '--units', 'mm',
                    '--user-origin', '40x40mm', '-o', out,
                    os.path.join(OUT, name + '.kicad_pcb')], check=True, capture_output=True)
    return out


def hardware(tmp):
    """Panel hardware; x = panel position, y = height, z = out of the panel."""
    T = L.PANEL_T
    m = Mesh()
    for ref, px in L.PX.items():
        if ref == 'J1':
            z = L.JACK_AXIS - L.POT_AXIS
            m.cyl('z', (px, z, 0), 3.7, 14.0, STEEL)          # ferrule nut
            m.cyl('z', (px, z, 3.7), 0.2, 6.35, BLACK)
        else:
            m.cyl('z', (px, 0, 0), 2.0, 11.0, STEEL)          # nut
            m.cyl('z', (px, 0, 3.0), 14.0, 19.0, BLACK)       # knob
            m.box((px - 0.5, 4.0, 17.0), (px + 0.5, 9.5, 17.3), CREAM)
    px, pz = L.WIRED['SW1']
    m.cyl('z', (px, pz, 0), 2.0, 8.0, STEEL)
    m.cyl('z', (px, pz, 2.0), 9.0, 2.8, STEEL)
    m.box((px - 6.5, pz - 4, -T - 10), (px + 6.5, pz + 4, -T), BLUE)
    px, pz = L.WIRED['SW2']
    m.cyl('z', (px, pz, 0), 3.0, 16.0, STEEL)
    m.cyl('z', (px, pz, 3.0), 13.0, 5.0, STEEL)
    m.box((px - 6.7, pz - 11.3, -T - 20), (px + 6.7, pz + 11.3, -T), BLACK)
    px, pz = L.WIRED['D2']
    m.cyl('z', (px, pz, 0), 1.5, 8.0, BLACK)           # clip
    m.cyl('z', (px, pz, -T - 8), 8 + T + 4.0, 5.0, RED)  # LED
    px, pz = L.WIRED['F1']
    m.cyl('z', (px, pz, 0), 4.0, 15.0, BLACK)
    m.cyl('z', (px, pz, -T - 33), 33.0, 12.7, BLACK)
    px, pz = L.WIRED['J7']
    m.cyl('z', (px, pz, 0), 2.5, 13.5, BLACK)            # Tensility 54-00402: bezel
    m.cyl('z', (px, pz, -T - 12.1), 12.1, 11.0, BLACK)   # 17.6 mm overall, so 12.1 mm behind a 3 mm panel
    m.cyl('z', (px, pz, -T - 3.6), 3.6, 15.0, STEEL)     # washer and 13 mm nut
    px, pz = L.WIRED['H1']
    m.cyl('z', (px, pz, 0), 2.5, 7.5, STEEL)
    m.cyl('z', (px, pz, -T - 13), 13.0, 4.0, STEEL)
    for sx in (-L.SCREW_DX, 0, L.SCREW_DX):
        for sz in (-L.SCREW_DY / 2, L.SCREW_DY / 2):
            m.cyl('z', (sx, sz, 0), 1.8, 8.0, BLACK)
    # board support ribs (brackets.svg), drawn as stepped blocks
    for name, board, px, depth, screws in L.RIBS:
        x0, x1 = px - L.RIB_T / 2, px + L.RIB_T / 2
        depth += L.RIB_OVER
        body = [(0, L.RIB_DROP), (depth, L.RIB_DROP), (depth, L.RIB_REAR), (0, L.RIB_FRONT)]
        m.prism([(x0, L.BOARD_Z - v, -T - u) for u, v in body],
                [(x1, L.BOARD_Z - v, -T - u) for u, v in body], PLY)
        for sc in screws:                                  # lands the board rests on
            m.box((x0, L.BOARD_Z - L.RIB_DROP, -T - min(sc + L.RIB_LAND, depth)),
                  (x1, L.BOARD_Z, -T - max(sc - L.RIB_LAND, 0)), PLY)
        for v0, v1 in L.RIB_TABS:
            m.box((x0, L.BOARD_Z - v1, -T), (x1, L.BOARD_Z - v0, 0.0), PLY)
        m.cyl('z', (px, L.BOARD_Z - L.RIB_SCREW, 0), 1.8, 5.5, STEEL)
    return m.write(os.path.join(tmp, 'hardware.wrl'))


def assembly(tmp, board_rot, board_sign, extra=()):
    """extra: (model path, offset) pairs in panel coordinates, written in mm."""
    b = pcbnew.NewBoard(os.path.join(tmp, 'assembly.kicad_pcb'))
    b.GetDesignSettings().SetBoardThickness(mm(L.PANEL_T))
    cx, cy = 200.0, 120.0

    def P(px, pz):
        return pcbnew.VECTOR2I(mm(cx + px), mm(cy - pz))

    def circle(px, pz, d):
        s = pcbnew.PCB_SHAPE(b)
        s.SetShape(pcbnew.SHAPE_T_CIRCLE)
        s.SetCenter(P(px, pz))
        s.SetEnd(P(px + d / 2.0, pz))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.1))
        b.Add(s)

    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(P(-L.PANEL_W / 2, L.PANEL_H / 2))
    s.SetEnd(P(L.PANEL_W / 2, -L.PANEL_H / 2))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(mm(0.1))
    b.Add(s)
    for ref, px in L.PX.items():
        circle(px, L.JACK_AXIS - L.POT_AXIS if ref == 'J1' else 0, 11.4 if ref == 'J1' else 7.2)
    for ref, d in (('SW1', 6.5), ('D2', 6.9), ('SW2', 12.7), ('F1', 12.7), ('J7', 10.9), ('H1', 4.3)):
        circle(L.WIRED[ref][0], L.WIRED[ref][1], d)
    for sx in (-L.SCREW_DX, 0, L.SCREW_DX):
        for sz in (-L.SCREW_DY / 2, L.SCREW_DY / 2):
            circle(sx, sz, L.SCREW_D)
    for name, board, px, depth, screws in L.RIBS:
        circle(px, L.BOARD_Z - L.RIB_SCREW, 3.2)

    fp = pcbnew.FOOTPRINT(b)
    fp.SetReference('ASSY')
    fp.Reference().SetVisible(False)
    fp.SetPosition(P(0, 0))
    add_model(fp, hardware(tmp))
    top = -L.POT_AXIS
    for name, px0 in (('preamp', L.PRE_PX0), ('poweramp', L.PA_PX0)):
        add_model(fp, board_vrml(name, tmp),
                  offset=(px0, top - 0.8, -L.PANEL_T), rot=board_rot, s=1.0)
    for path, offset in extra:
        add_model(fp, path, offset=offset)
    b.Add(fp)
    path = os.path.join(tmp, 'assembly.kicad_pcb')
    pcbnew.SaveBoard(path, b)
    return path


def stand(tmp):
    """The bench test stand (test_stand.svg): feet, sill and cross rail, as blocks."""
    import teststand as S
    T, half = L.PANEL_T, L.PANEL_H / 2
    base = -half - S.LIFT
    m = Mesh()
    for sx in (-L.SCREW_DX, L.SCREW_DX):
        x0, x1 = sx - 1.5, sx + 1.5

        def blk(u0, u1, v0, v1):
            m.box((x0, v0, -T - u1), (x1, v1, -T - u0), PLY)
        blk(0, S.HEEL, base, base + 18)                       # rail along the bench
        blk(-S.GROOVE, 0, base, base + S.LAP)                 # under the sill
        blk(-S.GROOVE - S.FINGER_W, -S.GROOVE, base, -half + S.FINGER)   # finger in front of the panel
        toe = [(-T - S.TOE, base), (-S.GROOVE - S.FINGER_W, base), (-S.GROOVE - S.FINGER_W, -half + S.FINGER),
               (-T - S.TOE, base + 10)]
        m.prism([(x0, v, -T - u) for u, v in toe], [(x1, v, -T - u) for u, v in toe], PLY)
        blk(0, 24, base + 18, half)                           # post against the panel
        brace = [(24, base + 18), (75, base + 18), (24, 5)]
        m.prism([(x0, v, -T - u) for u, v in brace], [(x1, v, -T - u) for u, v in brace], PLY)
    e, p = S.SILL_L / 2, L.PANEL_W / 2 + S.SIDE               # sill under the panel, with its ears
    m.box((-e, base, -T), (e, -half, 0), PLY)
    for a, b in ((-e, -p), (p, e)):
        m.box((a, -half, -T), (b, -half + S.EAR, 0), PLY)
    m.box((-S.RAIL_L / 2, base, -T - S.RAIL_U - 1.5), (S.RAIL_L / 2, base + 18, -T - S.RAIL_U + 1.5), PLY)
    return m.write(os.path.join(tmp, 'stand.wrl'))


def stand_only(tmp):
    """The stand alone. KiCad needs a board to render, so one is hidden inside the cross rail."""
    import teststand as S
    b = pcbnew.NewBoard(os.path.join(tmp, 'stand.kicad_pcb'))
    b.GetDesignSettings().SetBoardThickness(mm(1.6))
    cx, cy = 200.0, 120.0
    base = -L.PANEL_H / 2 - S.LIFT
    r = pcbnew.PCB_SHAPE(b)
    r.SetShape(pcbnew.SHAPE_T_RECT)
    r.SetStart(pcbnew.VECTOR2I(mm(cx - 150), mm(cy - base - 16)))
    r.SetEnd(pcbnew.VECTOR2I(mm(cx + 150), mm(cy - base - 2)))
    r.SetLayer(pcbnew.Edge_Cuts)
    r.SetWidth(mm(0.1))
    b.Add(r)
    fp = pcbnew.FOOTPRINT(b)
    fp.SetReference('STAND')
    fp.Reference().SetVisible(False)
    fp.SetPosition(pcbnew.VECTOR2I(mm(cx), mm(cy)))
    add_model(fp, stand(tmp), offset=(0, 0, L.PANEL_T + S.RAIL_U - 0.8))
    b.Add(fp)
    path = os.path.join(tmp, 'stand.kicad_pcb')
    pcbnew.SaveBoard(path, b)
    return path


def render(pcb, out, rotate, zoom=1.0, side='top'):
    subprocess.run(['kicad-cli', 'pcb', 'render', '--side', side, '--rotate', rotate,
                    '--perspective', '--zoom', str(zoom), '--background', 'opaque',
                    '--quality', QUALITY, '--width', '1800', '--height', '1000',
                    '-o', out, pcb], check=True, capture_output=True)
    print('wrote', out)


if __name__ == '__main__':
    part_models()
    tmp = tempfile.mkdtemp()
    os.makedirs(REND, exist_ok=True)
    rot = tuple(float(v) for v in sys.argv[1].split(',')) if len(sys.argv) > 1 else (-90, 0, 180)
    pcb = assembly(tmp, rot, 1)
    render(pcb, os.path.join(REND, 'assembly_front.png'), '-25,0,20', 0.9)
    render(pcb, os.path.join(REND, 'assembly_rear.png'), os.environ.get('REAR', '40,0,-25'), 0.8, side='bottom')
    # bench test stand: the feet alone, then holding the panel
    render(stand_only(tmp), os.path.join(REND, 'test_stand_3d.png'), '20,210,0', 0.85)
    pcb = assembly(tmp, rot, 1, extra=[(stand(tmp), (0, 0, 0))])
    render(pcb, os.path.join(REND, 'test_stand_panel_rear.png'), '20,210,0', 0.75)
    render(pcb, os.path.join(REND, 'test_stand_panel_front.png'), os.environ.get('FRONT', '20,30,0'), 0.75)

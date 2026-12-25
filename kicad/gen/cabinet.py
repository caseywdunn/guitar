"""Render the whole cabinet: shell, baffle, speaker, back frame, attenuator
and the assembled amp panel, assembled and exploded.

Run with the system Python:  /usr/bin/python3 cabinet.py
Writes kicad/render/cabinet_*.png. Panel dimensions are read off cabinet.svg
(6 mm stock; finger joints are not modelled). The speaker is a generic
8 inch driver shape, not a model of the Eight 15, and the attenuator is drawn
from attenuator.py. For checking fit and appearance only.

Cabinet coordinates (mm): x across the front (0 at the left seen from the
front), y front to back, z up. The render is built around the amp panel, so
every part is converted to panel coordinates (see assembly.py): panel x to
the right seen from behind, panel y up, panel z out of the back.
"""
import math
import os
import sys
import tempfile
import assembly as A
import attenuator as AT
import layout as L

T = 6.0                      # sheet thickness
W = H = 360.0                # outside width and height
D = 230.0                    # outside depth
BAFFLE_Y, BACK_Y = 20.0, 212.0          # front faces of the baffle and back frame
SPK_HOLE = 182.9
PORT = (20.1, 327.8, 75.1, 205.0)       # x0, x1 from the frame's side, y0, y1 from its top
CUTOUT = (26.0, 321.9, 240.9, 332.8)
PANEL_Z = H - T - (CUTOUT[2] + CUTOUT[3]) / 2      # panel centre height
PANEL_Y = BACK_Y + T + L.PANEL_T                  # panel outer face
# 'high' adds a floor, shadows and reflections, which hide more than they show here
QUALITY = os.environ.get('QUALITY', 'basic')
PLY, PLY_EDGE = (0.80, 0.66, 0.45), (0.70, 0.56, 0.36)
CONE, SURROUND, BASKET, MAGNET = (0.16, 0.15, 0.14), (0.05, 0.05, 0.05), (0.2, 0.2, 0.22), (0.3, 0.3, 0.32)
ALU, RES = (0.78, 0.78, 0.8), (0.72, 0.6, 0.2)


class Part:
    """A mesh built in cabinet coordinates, with an exploded shift along y."""
    def __init__(self, shift=0.0, lift=0.0):
        self.m = A.Mesh()
        self.shift, self.lift = shift, lift

    def pt(self, x, y, z):
        return (W / 2 - x, z + self.lift - PANEL_Z, y + self.shift - PANEL_Y)

    def box(self, x0, x1, y0, y1, z0, z1, color):
        a, b = self.pt(x0, y0, z0), self.pt(x1, y1, z1)
        self.m.box(tuple(map(min, a, b)), tuple(map(max, a, b)), color)

    def cyl_y(self, x, z, y0, length, d, color):
        self.m.cyl('z', self.pt(x, y0, z), length, d, color, n=48)

    def plate_with_hole(self, x0, x1, z0, z1, y0, y1, cx, cz, d, color, n=64):
        """A rectangular plate in the x-z plane with a round hole."""
        ring, rim = [], []
        for i in range(n):
            a = 2 * math.pi * i / n
            c, s = math.cos(a), math.sin(a)
            k = min((x1 - cx) / c if c > 1e-9 else (x0 - cx) / c if c < -1e-9 else 1e9,
                    (z1 - cz) / s if s > 1e-9 else (z0 - cz) / s if s < -1e-9 else 1e9)
            ring.append((cx + d / 2 * c, cz + d / 2 * s))
            rim.append((cx + k * c, cz + k * s))
        pts = [self.pt(x, y, z) for y in (y0, y1) for group in (ring, rim) for x, z in group]
        f = []
        for i in range(n):
            j = (i + 1) % n
            f += [(i, j, n + j, n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i),
                  (i, j, 2 * n + j, 2 * n + i), (n + i, n + j, 3 * n + j, 3 * n + i)]
        self.m._add(pts, f, color)

    def write(self, tmp, name):
        # every face twice, once per winding: the renderer culls back faces
        self.m.shapes = [(p, f + [tuple(reversed(q)) for q in f], c) for p, f, c in self.m.shapes]
        path = self.m.write(os.path.join(tmp, name + '.wrl'))
        text = open(path).read().replace('specularColor 0.2 0.2 0.2 shininess 0.3',
                                         'specularColor 0 0 0 shininess 0')   # matte
        open(path, 'w').write(text)
        return path


def shell(shift):
    p = Part(shift)
    p.box(0, T, 0, D, 0, H, PLY)
    p.box(W - T, W, 0, D, 0, H, PLY)
    p.box(T, W - T, 0, D, H - T, H, PLY_EDGE)
    p.box(T, W - T, 0, D, 0, T, PLY_EDGE)
    return p


def baffle(shift):
    p = Part(shift)
    p.plate_with_hole(T, W - T, T, H - T, BAFFLE_Y, BAFFLE_Y + T, W / 2, H / 2, SPK_HOLE, PLY)
    for dx in (-68.9, 68.9):
        for dz in (-68.9, 68.9):
            p.cyl_y(W / 2 + dx, H / 2 + dz, BAFFLE_Y - 1.5, 1.5, 8.0, A.BLACK)
    return p


def speaker(shift):
    p = Part(shift)
    y = BAFFLE_Y + T
    cx = cz = W / 2
    p.cyl_y(cx, cz, y, 3.0, 206.0, BASKET)             # mounting flange
    p.cyl_y(cx, cz, y - 0.5, 1.0, 180.0, SURROUND)     # surround
    for i, (d, depth) in enumerate(((160, 8), (130, 18), (100, 28), (70, 38))):
        p.cyl_y(cx, cz, y + depth - 8, 9.0, d, CONE)
    p.cyl_y(cx, cz, y + 26, 4.0, 46.0, SURROUND)       # dust cap
    for d, y0, ln in ((176, 3, 14), (150, 17, 14), (120, 31, 14), (92, 45, 12)):
        p.cyl_y(cx, cz, y + y0, ln, d, BASKET)         # basket
    # magnet as measured on the Eight 15: 85 mm across, its back 83 mm from the mounting face
    p.cyl_y(cx, cz, y + 57, 26.0, 85.0, MAGNET)
    return p


def back(shift):
    p = Part(shift)
    y0, y1 = BACK_Y, BACK_Y + T
    top = H - T                                         # frame top edge
    p.box(T, W - T, y0, y1, top - PORT[2], top, PLY)                         # top strip
    p.box(T, W - T, y0, y1, top - CUTOUT[2], top - PORT[3], PLY)             # middle rail
    p.box(T, W - T, y0, y1, T, top - CUTOUT[3], PLY)                         # bottom rail
    for (a, b, c, d) in (PORT, CUTOUT):
        p.box(T, T + a, y0, y1, top - d, top - c, PLY)
        p.box(T + b, W - T, y0, y1, top - d, top - c, PLY)
    return p


def attenuator(shift, lift=0.0):
    """Plate with the three resistors, inside the back frame's top strip; toggles through the wood."""
    p = Part(shift, lift)
    y0, y1 = BACK_Y, BACK_Y + T
    top = H - T
    # attenuator.py measures x from the left seen from outside, y down from the top panel
    def ax(x):
        return W - T - x

    def az(v):
        return top - v
    py = y0 - AT.SPACER - AT.PLATE_T
    p.box(ax(AT.PLATE_X0 + AT.PLATE_W), ax(AT.PLATE_X0), py, py + AT.PLATE_T,
          az(AT.PLATE_Y0 + AT.PLATE_H), az(AT.PLATE_Y0), ALU)
    for x in (AT.INSET, AT.PLATE_W - AT.INSET):
        for v in (AT.INSET, AT.PLATE_H - AT.INSET):
            p.cyl_y(ax(AT.PLATE_X0 + x), az(AT.PLATE_Y0 + v), py, AT.SPACER + AT.PLATE_T + T + 2, 4.0, A.STEEL)
    for name, value, cx, bl, bw, tl in AT.RES:
        p.box(ax(AT.PLATE_X0 + cx + bl / 2), ax(AT.PLATE_X0 + cx - bl / 2), py - 15, py,
              az(AT.STRIP_H / 2 + bw / 2), az(AT.STRIP_H / 2 - bw / 2), RES)
    for x, name, legend in AT.SWITCHES:
        p.cyl_y(ax(x), az(AT.SW_Y), y1, 2.5, 16.0, A.STEEL)
        p.cyl_y(ax(x), az(AT.SW_Y), y1 + 2.5, 13.0, 5.0, A.STEEL)
        p.box(ax(x) - 8, ax(x) + 8, y0 - 28, y0, az(AT.SW_Y) - 14, az(AT.SW_Y) + 14, A.BLACK)
    return p


def build(tmp, exploded):
    # the amp panel stays put; everything else moves forward in the exploded view
    shifts = {'back': -200, 'attenuator': -200, 'shell': -330, 'speaker': -560, 'baffle': -680} if exploded else {}
    lift = 150 if exploded else 0      # the attenuator is lifted clear of the frame it mounts on
    parts = [(fn(shifts.get(name, 0)).write(tmp, name + ('_x' if exploded else '')), (0, 0, 0))
             for name, fn in (('shell', shell), ('baffle', baffle), ('speaker', speaker), ('back', back))]
    parts.append((attenuator(shifts.get('attenuator', 0), lift).write(tmp, 'atten' + ('_x' if exploded else '')), (0, 0, 0)))
    face = A.Mesh()                    # panel face colour, over the board the renderer draws
    face.box((-L.PANEL_W / 2, -L.PANEL_H / 2, 0), (L.PANEL_W / 2, L.PANEL_H / 2, 0.3), (0.12, 0.12, 0.13))
    parts.append((face.write(os.path.join(tmp, 'face.wrl')), (0, 0, 0)))
    sub = os.path.join(tmp, 'x' if exploded else 'a')
    os.makedirs(sub, exist_ok=True)
    return A.assembly(sub, (-90, 0, 180), 1, extra=parts)


def render(pcb, name, rotate, zoom, side, pivot):
    import subprocess
    out = os.path.join(A.REND, name)
    subprocess.run(['kicad-cli', 'pcb', 'render', '--side', side, '--rotate', rotate,
                    '--perspective', '--zoom', str(zoom), '--pivot', pivot, '--background', 'opaque',
                    '--quality', QUALITY, '--width', '1800', '--height', '1300',
                    '-o', out, pcb], check=True, capture_output=True)
    print('wrote', out)


# name, rotation, zoom, side ('top' looks at the back, 'bottom' at the front), pivot in cm
CENTRE, CENTRE_X = '0,11,-11', '0,11,-44'
VIEWS = {
    False: [('cabinet_rear.png', '20,-30,0', 0.5, 'top', CENTRE),
            ('cabinet_rear_right.png', '20,30,0', 0.5, 'top', CENTRE),
            ('cabinet_rear_straight.png', '8,0,0', 0.5, 'top', CENTRE),
            ('cabinet_front.png', '20,30,0', 0.5, 'bottom', CENTRE)],
    True: [('cabinet_exploded.png', '20,-55,0', 0.27, 'top', CENTRE_X),
           ('cabinet_exploded_front.png', '20,-50,0', 0.27, 'bottom', CENTRE_X)],
}

if __name__ == '__main__':
    A.part_models()
    tmp = tempfile.mkdtemp()
    for exploded, views in VIEWS.items():
        pcb = build(tmp, exploded)
        for v in views:
            if len(sys.argv) < 2 or sys.argv[1] in v[0]:
                render(pcb, *v)

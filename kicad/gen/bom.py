"""Export kicad/bom.csv (both boards) and the schematic PDFs and PNGs.

Run from this directory:  python3 bom.py
Parts with an empty Footprint column are on the panel, wired to the board.
"""
import csv
import os
import subprocess
import tempfile

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FIELDS = 'Reference,${QUANTITY},Value,Spec,Manufacturer,MPN,Footprint'
LABELS = 'Refs,Qty,Value,Spec,Manufacturer,MPN,Footprint'

rows = []
for board in ('preamp', 'poweramp'):
    sch = os.path.join(OUT, board + '.kicad_sch')
    tmp = os.path.join(tempfile.mkdtemp(), 'bom.csv')
    subprocess.run(['kicad-cli', 'sch', 'export', 'bom', '--fields', FIELDS,
                    '--labels', LABELS, '--group-by', 'Value,Footprint,Spec',
                    '--ref-range-delimiter', '', '-o', tmp, sch],
                   check=True, capture_output=True)
    for r in list(csv.reader(open(tmp)))[1:]:
        rows.append([board] + r)
    subprocess.run(['kicad-cli', 'sch', 'export', 'pdf', '-o',
                    os.path.join(OUT, board + '.pdf'), sch],
                   check=True, capture_output=True)
    # PNG copy of the schematic, for the docs
    subprocess.run(['pdftoppm', '-r', '110', '-png', '-singlefile',
                    os.path.join(OUT, board + '.pdf'), os.path.join(OUT, board + '_schematic')],
                   check=True, capture_output=True)
# on the board but not in the schematic
rows.append(['poweramp', 'HS1,HS2', '2', 'Heatsink',
             'TO-220 heatsink, 41.9 x 25.4 mm, 38.1 mm tall, 3.7 K/W, centre web with a device '
             'hole, two solder pins 25.4 mm apart', 'Aavid', '529802B02500G',
             'amp:Heatsink_Aavid_529802_42x25mm_2xDrill2.7mm'])
# hardware: not in either schematic. Dimensions are from the makers' drawings.
for refs, qty, value, spec, mfr, mpn in (
    ('RV1-RV4', 4, 'Knob', 'push-on, for a 6 mm shaft with 18 teeth; 18.5 mm dia, 18 mm tall, black with a white '
     'line. Bore depth not dimensioned on the drawing', 'Davies Molding', '1106WA'),
    ('Q7,Q10,Q11', 3, 'Insulating pad', 'Sil-Pad 400, 0.18 mm, 19.05 x 12.7 mm, hole 3.73 mm (TO-220 shape; '
     'larger than Q7 needs, trim if wanted)', 'Bergquist', 'SP400-0.007-00-54'),
    ('Q10,Q11', 2, 'Shoulder washer', 'insulating bush for the TO-220 tab: 5.46 mm OD, 2.95 mm bore, shoulder '
     '3.43 mm dia and 0.81 mm long', 'Aavid', '7721-7PPSG'),
    ('Q10,Q11', 2, 'Screw M3 x 12', 'steel, zinc plated, pan head, slotted; transistor to heatsink web',
     'Keystone', '29314'),
    ('C3,C5,C20', 3, 'Socket strip, 3 way', 'machined-pin socket, 2.54 mm pitch, takes 0.38 to 0.56 mm leads; '
     'pull the middle pin and fit across the 5 mm pads', 'Samtec', 'SS-103-T-2'),
    ('D2', 1, 'LED clip and ring', 'for a 5 mm LED; panel hole 6.8 to 7.0 mm, panel 0.8 to 3.2 mm thick',
     'Essentra', 'LEDCR-174'),
    ('boards and ribs', 10, 'Screw M3 x 10', 'nylon, pan head, Phillips; boards to ribs and ribs to panel. '
     'The rib slots are 9 mm deep, so no longer than 10 mm', 'Essentra', '50M030050P010'),
    ('boards, ribs, heatsinks', 12, 'Nut M3', 'steel hex, 5.5 mm across flats, 2.4 mm thick; fits the 5.6 x 2.6 mm '
     'rib pockets', 'Keystone', '4708'),
):
    rows.append(['hardware', refs, str(qty), value, spec, mfr, mpn, ''])
with open(os.path.join(OUT, 'bom.csv'), 'w', newline='') as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL)
    w.writerow(['Board'] + LABELS.split(','))
    w.writerows(rows)
print('%d lines, %d parts' % (len(rows), sum(int(r[2]) for r in rows)))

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
with open(os.path.join(OUT, 'bom.csv'), 'w', newline='') as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL)
    w.writerow(['Board'] + LABELS.split(','))
    w.writerows(rows)
print('%d lines, %d parts' % (len(rows), sum(int(r[2]) for r in rows)))

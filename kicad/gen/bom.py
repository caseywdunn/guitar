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
# Parts that are not in either schematic (heatsinks, knobs, insulators, screws, shunts)
# are kept by hand in kicad/extras.csv, one line each, with the quantity for one amp.
# Its last column, "Order at least", is a floor on the order quantity (tools/suppliers.py).
with open(os.path.join(OUT, 'extras.csv'), newline='') as f:
    extras = list(csv.reader(f))[1:]
rows += [r[:8] for r in extras]
with open(os.path.join(OUT, 'bom.csv'), 'w', newline='') as f:
    w = csv.writer(f, quoting=csv.QUOTE_ALL)
    w.writerow(['Board'] + LABELS.split(','))
    w.writerows(rows)
print('%d lines, %d parts' % (len(rows), sum(int(r[2]) for r in rows)))

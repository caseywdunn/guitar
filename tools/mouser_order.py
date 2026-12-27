#!/usr/bin/env python3
"""Write the Mouser order sheet, kicad/mouser_order.csv, from kicad/sourcing.csv.

One line per part: Mouser part number, order quantity, maker's part number,
description. It is the file to upload to Mouser's BOM tool, which asks which
column is the part number and which the quantity. This script sends nothing
anywhere and reads no key."""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'kicad', 'sourcing.csv')
OUT = os.path.join(HERE, '..', 'kicad', 'mouser_order.csv')

rows, missing = [], []
for r in csv.DictReader(open(SRC, newline='')):
    if r['MPN'] == 'TOTAL':
        continue
    if not r['Mouser part']:
        missing.append(r['MPN'])
        continue
    rows.append([r['Mouser part'], r['Order qty'], r['MPN'], r['Description']])
with open(OUT, 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Mouser Part Number', 'Quantity', 'Manufacturer Part Number', 'Description'])
    w.writerows(rows)
print('wrote %s: %d lines, %d parts' % (os.path.relpath(OUT), len(rows), sum(int(r[1]) for r in rows)))
if missing:
    print('NOT ON THE SHEET (no Mouser part number): %s' % ' '.join(missing))

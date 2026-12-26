#!/usr/bin/env python3
"""Look parts up at Mouser and Digi-Key through their product search APIs.

    python3 tools/suppliers.py part  MPN [MPN ...]   exact part numbers, both suppliers
    python3 tools/suppliers.py find  "keywords"      keyword search, both suppliers
    python3 tools/suppliers.py bom                   every part number in kicad/bom.csv

Keys are read from tools/.suppliers.json, which git ignores:
    mouser_api_key                              Mouser Search API
    digikey_client_id, digikey_client_secret    Digi-Key Product Information V4
A supplier with no key is skipped. `bom` writes kicad/sourcing.csv with the
quantity needed, and stock and price at each supplier.
"""
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
KEYFILE = os.path.join(HERE, '.suppliers.json')
BOM = os.path.join(HERE, '..', 'kicad', 'bom.csv')
OUT = os.path.join(HERE, '..', 'kicad', 'sourcing.csv')
API = 'https://api.mouser.com/api/v1/search/%s?apiKey=%s'
PAUSE = 2.2          # seconds between calls; the free key allows 30 a minute


def secret(name):
    """A value from the key file, or '' when it is absent or still a placeholder."""
    try:
        k = json.load(open(KEYFILE)).get(name, '')
    except (OSError, ValueError) as e:
        sys.exit('cannot read %s: %s' % (KEYFILE, e))
    return '' if 'PASTE' in k else k.strip()


def key():
    k = secret('mouser_api_key')
    if not k:
        sys.exit('put the Mouser search key in %s first' % KEYFILE)
    return k


def call(endpoint, body):
    req = urllib.request.Request(
        API % (endpoint, key()), data=json.dumps(body).encode(),
        headers={'Content-Type': 'application/json', 'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit('Mouser API error %s: %s' % (e.code, e.read()[:300].decode('utf8', 'replace')))
    if d.get('Errors'):
        sys.exit('Mouser API error: %s' % d['Errors'])
    return (d.get('SearchResults') or {}).get('Parts') or []


def by_part(mpn):
    return call('partnumber', {'SearchByPartRequest': {
        'mouserPartNumber': mpn, 'partSearchOptions': 'Exact'}})


def by_keyword(words, records=50, start=0):
    return call('keyword', {'SearchByKeywordRequest': {
        'keyword': words, 'records': records, 'startingRecord': start,
        'searchOptions': 'None', 'searchWithYourSignUpLanguage': 'English'}})


def stock(p):
    a = p.get('AvailabilityInStock')
    if a not in (None, ''):
        return str(a)
    return (p.get('Availability') or '').replace(' In Stock', '') or '0'


def price(p, qty=1):
    best = ''
    for b in p.get('PriceBreaks') or []:
        if int(b.get('Quantity', 0)) <= qty:
            best = b.get('Price', '')
    return best


def row(p):
    return {'MPN': p.get('ManufacturerPartNumber', ''),
            'Manufacturer': p.get('Manufacturer', ''),
            'Mouser': p.get('MouserPartNumber', ''),
            'Stock': stock(p),
            'Price1': price(p, 1), 'Price10': price(p, 10),
            'Status': p.get('LifecycleStatus') or '',
            'Lead': p.get('LeadTime', ''),
            'Description': p.get('Description', ''),
            'Datasheet': p.get('DataSheetUrl', '')}


# ---- Digi-Key ----
DK = 'https://api.digikey.com'
_token = {}


def dk_headers():
    cid = secret('digikey_client_id')
    if not _token or _token['until'] < time.time():
        body = urllib.parse.urlencode({
            'client_id': cid, 'client_secret': secret('digikey_client_secret'),
            'grant_type': 'client_credentials'}).encode()
        try:
            with urllib.request.urlopen(DK + '/v1/oauth2/token', data=body, timeout=30) as r:
                t = json.load(r)
        except urllib.error.HTTPError as e:
            sys.exit('Digi-Key sign-in failed: HTTP %s' % e.code)
        _token.update(value=t['access_token'], until=time.time() + t.get('expires_in', 600) - 60)
    return {'Authorization': 'Bearer ' + _token['value'], 'X-DIGIKEY-Client-Id': cid,
            'X-DIGIKEY-Locale-Site': 'US', 'X-DIGIKEY-Locale-Language': 'en',
            'X-DIGIKEY-Locale-Currency': 'USD', 'Content-Type': 'application/json'}


def dk_search(words, limit=50, offset=0):
    req = urllib.request.Request(
        DK + '/products/v4/search/keyword', headers=dk_headers(),
        data=json.dumps({'Keywords': words, 'Limit': limit, 'Offset': offset}).encode())
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r).get('Products') or []
    except urllib.error.HTTPError as e:
        sys.exit('Digi-Key API error %s: %s' % (e.code, e.read()[:300].decode('utf8', 'replace')))


def dk_row(p):
    var = p.get('ProductVariations') or []
    # the variation sold one at a time (cut tape, bulk, tray), not a full reel
    one = [v for v in var if (v.get('MinimumOrderQuantity') or 1) == 1] or var

    def at(qty):
        best = ''
        for v in one[:1]:
            for b in v.get('StandardPricing') or []:
                if b['BreakQuantity'] <= qty:
                    best = '$%.2f' % b['UnitPrice'] if b['UnitPrice'] >= 0.1 else '$%.4f' % b['UnitPrice']
        return best
    return {'MPN': p.get('ManufacturerProductNumber', ''),
            'Manufacturer': (p.get('Manufacturer') or {}).get('Name', ''),
            'DigiKey': one[0].get('DigiKeyProductNumber', '') if one else '',
            'Stock': str(p.get('QuantityAvailable', 0)),
            'Price1': at(1), 'Price10': at(10),
            'Status': (p.get('ProductStatus') or {}).get('Status', ''),
            'Lead': '%s weeks' % p['ManufacturerLeadWeeks'] if p.get('ManufacturerLeadWeeks') else '',
            'Description': (p.get('Description') or {}).get('ProductDescription', ''),
            'Params': {x['ParameterText']: x['ValueText'] for x in p.get('Parameters') or []},
            'Datasheet': p.get('DatasheetUrl', '')}


def dk_part(mpn):
    return [r for r in (dk_row(p) for p in dk_search(mpn, 10))
            if r['MPN'].upper() == mpn.upper()]


def show(rows, tag=''):
    for r in rows:
        print('%s%-24s %-14s stock %-7s %-8s %-10s %s' % (
            tag, r['MPN'], r['Manufacturer'][:14], r['Stock'], r['Price1'],
            r['Status'][:10], r['Description'][:60]))


def pick(rows):
    """The listing with the most stock (a part can have several)."""
    return max(rows, key=lambda f: int(f['Stock']) if f['Stock'].isdigit() else 0) if rows else None


def main(argv):
    if len(argv) < 2 or argv[1] not in ('part', 'find', 'bom'):
        sys.exit(__doc__)
    mouser, digikey = bool(secret('mouser_api_key')), bool(secret('digikey_client_id'))
    if not (mouser or digikey):
        sys.exit('no keys in %s' % KEYFILE)

    def lookup(m):
        mo = dk = None
        if mouser:
            found = [row(p) for p in by_part(m)]
            mo = pick([f for f in found if f['MPN'].upper() == m.upper()])
            time.sleep(PAUSE)
        if digikey:
            dk = pick(dk_part(m))
        return mo, dk

    if argv[1] == 'part':
        for m in argv[2:]:
            mo, dk = lookup(m)
            show([mo], 'Mouser    ') if mo else print('Mouser    %-24s not found' % m) if mouser else None
            show([dk], 'Digi-Key  ') if dk else print('Digi-Key  %-24s not found' % m) if digikey else None
    elif argv[1] == 'find':
        words = ' '.join(argv[2:])
        if mouser:
            show([row(p) for p in by_keyword(words)], 'Mouser    ')
        if digikey:
            show([dk_row(p) for p in dk_search(words)], 'Digi-Key  ')
    else:
        need = {}
        for r in csv.DictReader(open(BOM)):
            if r['MPN']:
                need[r['MPN']] = need.get(r['MPN'], 0) + int(r['Qty'])
        cols = ['MPN', 'Qty', 'Mouser stock', 'Mouser price', 'Mouser status', 'Mouser part',
                'DigiKey stock', 'DigiKey price', 'DigiKey status', 'DigiKey part', 'Description']
        out = []
        print('%-24s %4s  %-28s %s' % ('part', 'qty', 'Mouser', 'Digi-Key'))
        for m, q in need.items():
            mo, dk = lookup(m)
            out.append({'MPN': m, 'Qty': q,
                        'Mouser stock': mo['Stock'] if mo else 'not found',
                        'Mouser price': mo['Price1'] if mo else '',
                        'Mouser status': mo['Status'] if mo else '',
                        'Mouser part': mo['Mouser'] if mo else '',
                        'DigiKey stock': dk['Stock'] if dk else 'not found',
                        'DigiKey price': dk['Price1'] if dk else '',
                        'DigiKey status': dk['Status'] if dk else '',
                        'DigiKey part': dk['DigiKey'] if dk else '',
                        'Description': (mo or dk or {}).get('Description', '')})
            o = out[-1]
            print('%-24s %4d  %-7s %-8s %-11s %-7s %-8s %s' % (
                m, q, o['Mouser stock'], o['Mouser price'], o['Mouser status'][:11],
                o['DigiKey stock'], o['DigiKey price'], o['DigiKey status']))
        with open(OUT, 'w', newline='') as f:
            w = csv.DictWriter(f, cols)
            w.writeheader()
            w.writerows(out)
        print('wrote', os.path.relpath(OUT))


if __name__ == '__main__':
    main(sys.argv)

#!/usr/bin/env python3
"""Look parts up at Mouser and Digi-Key through their product search APIs.

    python3 tools/suppliers.py part  MPN [MPN ...]   exact part numbers, both suppliers
    python3 tools/suppliers.py find  "keywords"      keyword search, both suppliers
    python3 tools/suppliers.py bom                   every part number in kicad/bom.csv
    python3 tools/suppliers.py bom --refresh         the same, looking every part up again
    python3 tools/suppliers.py bom --refresh MPN ...   look only these parts up again

Keys are read from tools/.suppliers.json, which git ignores:
    mouser_api_key                              Mouser Search API
    digikey_client_id, digikey_client_secret    Digi-Key Product Information V4
A supplier with no key is skipped. `bom` writes kicad/sourcing.csv with the
quantity needed, and stock, unit price and line total at each supplier, and
a grand total. Three quantities are listed: per amp, for the build (AMPS
amps), and the order. The order rounds inexpensive parts (under CHEAP each)
up to the next ten, and to a larger price break when that costs no more than
a dollar extra, so there are spares. Lookups are kept in kicad/prices.json with the date they were
made, so `bom` only asks the suppliers about parts it has not seen; use
--refresh when the prices or stock are stale.
"""
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
KEYFILE = os.path.join(HERE, '.suppliers.json')
BOM = os.path.join(HERE, '..', 'kicad', 'bom.csv')
OUT = os.path.join(HERE, '..', 'kicad', 'sourcing.csv')
CACHE = os.path.join(HERE, '..', 'kicad', 'prices.json')
API = 'https://api.mouser.com/api/v1/search/%s?apiKey=%s'
AMPS = 2             # amps to buy parts for
CHEAP = 0.60         # parts under this unit price are rounded up for spares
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


def money(text):
    """'$1,234.50' as a number; None when there is no price."""
    t = ''.join(c for c in str(text) if c.isdigit() or c == '.')
    return float(t) if t else None


def unit_at(r, qty):
    """Unit price at an order quantity, from a row's price breaks; None if unpriced."""
    best = None
    for q, v in r.get('Breaks') or []:
        if v is not None and (q <= qty or best is None):
            best = v
    return best


def row(p):
    return {'MPN': p.get('ManufacturerPartNumber', ''),
            'Manufacturer': p.get('Manufacturer', ''),
            'Mouser': p.get('MouserPartNumber', ''),
            'Stock': stock(p),
            'Price1': price(p, 1), 'Price10': price(p, 10),
            'Breaks': [(int(b.get('Quantity', 0)), money(b.get('Price', ''))) for b in p.get('PriceBreaks') or []],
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
            'Breaks': [(b['BreakQuantity'], b['UnitPrice']) for v in one[:1] for b in v.get('StandardPricing') or []],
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
        pins = {}                             # headers cut from a 40-way strip: count pins, buy strips
        for r in csv.DictReader(open(BOM)):
            if not r['MPN']:
                continue
            cut = re.search(r'PinHeader_1x(\d+)_', r['Footprint']) if '40-way strip' in r['Spec'] else None
            if cut:
                pins[r['MPN']] = pins.get(r['MPN'], 0) + int(cut.group(1)) * int(r['Qty'])
            else:
                need[r['MPN']] = need.get(r['MPN'], 0) + int(r['Qty'])
        build = {m: q * AMPS for m, q in need.items()}
        for m, n in pins.items():
            need[m] = need.get(m, 0) + -(-n // 40)
            build[m] = build.get(m, 0) + -(-n * AMPS // 40)
            print('%s: %d pins to cut per amp, %d strip(s) of 40 for %d amps' % (m, n, -(-n * AMPS // 40), AMPS))

        floor = {}                            # kicad/extras.csv can ask for more: "Order at least"
        xp = os.path.join(os.path.dirname(BOM), 'extras.csv')
        if os.path.exists(xp):
            for x in csv.DictReader(open(xp, newline='')):
                if x.get('Order at least', '').strip():
                    floor[x['MPN']] = int(x['Order at least'])

        def order_qty(r, q):                  # round inexpensive parts up, for the price break and for spares
            u1 = unit_at(r, 1) if r else None
            if u1 is None or u1 >= CHEAP:
                return q
            n = max(10, -(-q // 10) * 10)
            base = unit_at(r, n) * n
            for bq, bp in r.get('Breaks') or []:
                if bp is not None and bq > n and bq * bp <= base + 1.0:
                    n = bq
            return n
        fresh = argv[2:] and argv[2] == '--refresh'
        again = set(argv[3:]) if fresh else set()
        known = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
        today = time.strftime('%Y-%m-%d')

        def cached(m):                        # the saved lookup, or a new one
            if m not in known or (fresh and (not again or m in again)):
                mo, dk = lookup(m)
                for r in (mo, dk):
                    if r:
                        r.pop('Params', None)
                known[m] = {'fetched': today, 'mouser': mo, 'digikey': dk}
                with open(CACHE, 'w') as f:   # saved as it goes, so a stopped run keeps its work
                    json.dump(known, f, indent=1, sort_keys=True)
            k = known[m]
            return k['mouser'], k['digikey']

        cols = ['MPN', 'Qty per amp', 'Qty for %d amps' % AMPS, 'Order qty', 'Mouser stock', 'Mouser price', 'Mouser total', 'Mouser status', 'Mouser part',
                'DigiKey stock', 'DigiKey price', 'DigiKey total', 'DigiKey status', 'DigiKey part', 'Description']
        total = {'Mouser': 0.0, 'DigiKey': 0.0}
        exact = {'Mouser': 0.0, 'DigiKey': 0.0}       # with nothing rounded up
        missing = {'Mouser': 0, 'DigiKey': 0}

        def cost(who, r, q, b):               # unit price at the order quantity, and the line total
            u = unit_at(r, q) if r else None
            if u is None:
                missing[who] += 1
                return '', ''
            total[who] += u * q
            exact[who] += unit_at(r, b) * b
            return ('$%.2f' % u if u >= 0.1 else '$%.4f' % u), '$%.2f' % (u * q)
        out = []
        print('%-24s %4s  %-28s %s' % ('part', 'qty', 'Mouser', 'Digi-Key'))
        for m, q in need.items():
            mo, dk = cached(m)
            per, b = q, build[m]
            q = max(order_qty(mo or dk, b), floor.get(m, 0))
            mu, mt = cost('Mouser', mo, q, b)
            du, dt = cost('DigiKey', dk, q, b)
            out.append({'MPN': m, 'Qty per amp': per, cols[2]: b, 'Order qty': q,
                        'Mouser stock': mo['Stock'] if mo else 'not found',
                        'Mouser price': mu, 'Mouser total': mt,
                        'Mouser status': mo['Status'] if mo else '',
                        'Mouser part': mo['Mouser'] if mo else '',
                        'DigiKey stock': dk['Stock'] if dk else 'not found',
                        'DigiKey price': du, 'DigiKey total': dt,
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
            w.writerow({'MPN': 'TOTAL', 'Qty per amp': sum(need.values()), cols[2]: sum(build.values()),
                        'Order qty': sum(o['Order qty'] for o in out),
                        'Mouser total': '$%.2f' % total['Mouser'], 'DigiKey total': '$%.2f' % total['DigiKey'],
                        'Description': 'lines with no price: Mouser %d, Digi-Key %d; without rounding up: Mouser $%.2f, Digi-Key $%.2f'
                                       % (missing['Mouser'], missing['DigiKey'], exact['Mouser'], exact['DigiKey'])})
        dates = sorted(known[m]['fetched'] for m in need)
        print('prices looked up between %s and %s (kicad/prices.json; --refresh to look again)' % (dates[0], dates[-1]))
        print('total  Mouser $%.2f (%d lines unpriced)   Digi-Key $%.2f (%d lines unpriced)' % (
            total['Mouser'], missing['Mouser'], total['DigiKey'], missing['DigiKey']))
        print('without rounding up: Mouser $%.2f   Digi-Key $%.2f' % (exact['Mouser'], exact['DigiKey']))
        print('wrote', os.path.relpath(OUT))


if __name__ == '__main__':
    main(sys.argv)

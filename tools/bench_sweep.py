"""Frequency sweep of a build on the bench: SDG1032X -> device -> SDS1202X-E.

Channel 1 (x10) on the device input, channel 2 (x10) on its output.
  python bench_sweep.py <device> <label> [vpp]
writes data/<device>/sweep_<label>.json, e.g. data/preamp-bb1/sweep_t50_b50.json
"""
import sys, os, time, math, json
import numpy as np
import preamp_test as pt
import instruments

_where = instruments.addresses()
pt.GEN, pt.SCOPE = _where['gen'], _where['scope']
FREQS = [50, 80, 120, 200, 300, 400, 600, 800, 1000, 1500, 2000, 3000, 4000, 6000, 8000, 10000]
STEPS = [1e-3 * m * 10 ** e for e in range(0, 4) for m in (1, 2, 5)]


def point(r, f, vpp):
    r.gen(f, vpp)
    r.s.write('TRMD AUTO')
    r.s.write('TDIV %g' % r.tdiv_for(f))
    r.s.write('C1:VDIV %g' % min(x for x in STEPS if x >= vpp / 6))
    r.s.write('C2:VDIV 2')
    time.sleep(1.0)
    pk = r.meas('C2', 'PKPK')
    r.s.write('C2:VDIV %g' % min([x for x in STEPS if x >= pk / 6] or [5]))
    time.sleep(1.2)
    r.s.write('STOP')
    time.sleep(0.4)
    out = {}
    for ch in ('C1', 'C2'):
        t, v = r.waveform(ch)
        a, ph, dc = pt.sine_fit(t, v, f)
        out[ch] = (a, ph, pt.thd(t, v, f)[0])
    (a1, p1, _), (a2, p2, th) = out['C1'], out['C2']
    return {'freq': f, 'in_vpp': 2 * a1, 'out_vpp': 2 * a2, 'gain': a2 / a1,
            'gain_db': 20 * math.log10(a2 / a1), 'phase_deg': (p2 - p1 + 180) % 360 - 180,
            'thd_pct': th}


if __name__ == '__main__':
    device, label = sys.argv[1], sys.argv[2]
    vpp = float(sys.argv[3]) if len(sys.argv) > 3 else 0.02
    r = pt.Rig()
    r.gen_out(True)
    rows = [point(r, f, vpp) for f in FREQS]
    r.s.write('TRMD AUTO')
    r.gen(1000, vpp)
    r.close()
    # levels relative to 1 kHz use the output alone: the generator is flat, and
    # the input probe has proved less reliable than the generator setting
    ref = next(x for x in rows if x['freq'] == 1000)['out_vpp']
    for x in rows:
        x['rel_db'] = 20 * math.log10(x['out_vpp'] / ref)
        x['gain_re_set_db'] = 20 * math.log10(x['out_vpp'] / vpp)
        print('%6d Hz  ch1 %5.1f mVpp  out %7.1f mVpp  gain re setting %6.2f dB  rel 1k %+6.1f dB  thd %.1f%%'
              % (x['freq'], x['in_vpp'] * 1e3, x['out_vpp'] * 1e3, x['gain_re_set_db'], x['rel_db'], x['thd_pct']))
    d = os.path.join(os.path.dirname(__file__), '..', 'data', device)
    os.makedirs(d, exist_ok=True)
    json.dump({'device': device, 'label': label, 'drive_vpp': vpp,
               'date': time.strftime('%Y-%m-%d %H:%M'), 'rows': rows},
              open(os.path.join(d, 'sweep_%s.json' % label), 'w'), indent=1)

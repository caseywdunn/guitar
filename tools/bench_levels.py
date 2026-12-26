"""Gain and distortion against drive level at one frequency, on the bench.

Channel 1 (x10) on the device input, channel 2 (x10) on its output.
  python bench_levels.py <device> <label> [freq] [vpp ...]
writes data/<device>/levels_<label>.json
"""
import sys, os, time, json
import preamp_test as pt
import instruments

_where = instruments.addresses()
pt.GEN, pt.SCOPE = _where['gen'], _where['scope']
STEPS = [1e-3 * m * 10 ** e for e in range(0, 4) for m in (1, 2, 5)]


def point(r, f, vpp):
    r.gen(f, vpp)
    r.s.write('TRMD AUTO')
    r.s.write('C1:VDIV %g' % min(x for x in STEPS if x >= vpp / 6))
    r.s.write('C2:VDIV 2')
    time.sleep(1.2)
    pk = r.meas('C2', 'PKPK')
    r.s.write('C2:VDIV %g' % min([x for x in STEPS if x >= pk / 6] or [5]))
    time.sleep(1.5)
    r.s.write('STOP')
    time.sleep(0.5)
    t, v = r.waveform('C1')
    a1, p1, _ = pt.sine_fit(t, v, f)
    t, v = r.waveform('C2')
    a2, p2, dc = pt.sine_fit(t, v, f)
    th, am = pt.thd(t, v, f)
    return {'set_vpp': vpp, 'in_vpp': 2 * a1, 'out_vpp': 2 * a2, 'gain': a2 / a1,
            'phase_deg': (p2 - p1 + 180) % 360 - 180, 'thd_pct': th,
            'h2_pct': am[1] / am[0] * 100, 'h3_pct': am[2] / am[0] * 100,
            'peak_pos': float(v.max() - dc), 'peak_neg': float(v.min() - dc),
            'raw_vpp': float(v.max() - v.min())}


if __name__ == '__main__':
    device, label = sys.argv[1], sys.argv[2]
    f = float(sys.argv[3]) if len(sys.argv) > 3 else 1000.0
    levels = [float(x) for x in sys.argv[4:]] or [0.004, 0.01, 0.02, 0.1, 0.3, 0.6]
    r = pt.Rig()
    r.gen_out(True)
    r.s.write('TDIV %g' % r.tdiv_for(f))
    rows = [point(r, f, v) for v in levels]
    r.s.write('TRMD AUTO')
    r.gen(f, 0.02)
    r.close()
    for x in rows:
        print('set %5.0f mV  ch1 %6.1f mVpp  out %7.0f mVpp  gain %6.1f  phase %4.0f  '
              'thd %5.1f%%  H2 %5.1f%%  H3 %5.1f%%  peaks %+.2f/%+.2f V'
              % (x['set_vpp'] * 1e3, x['in_vpp'] * 1e3, x['out_vpp'] * 1e3, x['gain'],
                 x['phase_deg'], x['thd_pct'], x['h2_pct'], x['h3_pct'], x['peak_pos'], x['peak_neg']))
    d = os.path.join(os.path.dirname(__file__), '..', 'data', device)
    os.makedirs(d, exist_ok=True)
    json.dump({'device': device, 'label': label, 'freq': f,
               'date': time.strftime('%Y-%m-%d %H:%M'), 'rows': rows},
              open(os.path.join(d, 'levels_%s.json' % label), 'w'), indent=1)

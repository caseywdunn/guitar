"""Output noise of a build on the bench: input shorted, generator unplugged.

Channel 2 on the device output with the probe switched to x1 (through a x10
probe the scope's own noise is too high). Takes several captures and reports
the audio-band level, mains hum, the level by band and how spiky the trace is.
  python bench_noise.py <device> <label>
writes data/<device>/noise_<label>.json
"""
import sys, os, time, json
import numpy as np
import preamp_test as pt
import instruments

_where = instruments.addresses()
pt.GEN, pt.SCOPE = _where['gen'], _where['scope']
BANDS = ((20, 250), (300, 1000), (1000, 2000), (2000, 5000), (5000, 10000), (10000, 20000))
RANGES = (0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5)


def capture(r, vdiv, tdiv=0.02):
    r.s.write('TRMD AUTO')
    r.s.write('TDIV %g' % tdiv)
    r.s.write('C2:VDIV %g' % vdiv)
    time.sleep(max(1.5, tdiv * 35))
    r.s.write('STOP')
    time.sleep(0.6)
    t, v = r.waveform('C2')
    return t, v - v.mean(), float(r.s.query('C2:VDIV?'))


def analyse(t, v, vdiv):
    fs = 1 / (t[1] - t[0])
    w = np.hanning(len(v))
    p = (np.abs(np.fft.rfft(v * w)) ** 2) * 2 / (len(v) * (w ** 2).sum())   # V^2 per bin
    f = np.fft.rfftfreq(len(v), 1 / fs)
    rms = lambda lo, hi: float(np.sqrt(p[(f >= lo) & (f <= hi)].sum() / 1.5))  # 1.5: Hann noise bandwidth
    line = lambda c, h: float(np.sqrt(p[(f > c - h) & (f < c + h)].sum()))
    return {'vdiv': vdiv, 'fs': fs, 'total': float(v.std()), 'pkpk': float(v.max() - v.min()),
            'robust': float(np.median(np.abs(v - np.median(v))) / 0.6745),
            'audio': rms(20, 20000), 'hiss': rms(250, 20000),
            'h60': line(60, 8), 'h120': line(120, 8), 'h180': line(180, 8), 'l27k': line(27800, 800),
            'dens': [float((np.median(p[(f >= lo) & (f < hi)]) / f[1] / 0.69) ** .5) for lo, hi in BANDS]}


if __name__ == '__main__':
    device, label = sys.argv[1], sys.argv[2]
    r = pt.Rig()
    if not os.environ.get('KEEP_GEN'):       # KEEP_GEN=1: leave the generator as set
        r.gen_out(False)
    r.s.write('C2:ATTN 1')
    r.s.write('C2:CPL A1M')
    r.s.write('TRSE EDGE,SR,C2,HT,OFF')
    for vdiv in RANGES:                      # smallest range that holds the trace
        t, v, act = capture(r, vdiv)
        if np.abs(v).max() < 3.6 * act:
            break
    runs = [analyse(t, v, act)]
    for _ in range(4):
        runs.append(analyse(*capture(r, act)))
    r.s.write('TRSE EDGE,SR,C1,HT,OFF')
    r.s.write('TRMD AUTO')
    r.close()
    m = lambda k: float(np.median([x[k] for x in runs])) * 1e3
    print('%s: %g V/div  total %.3f mV rms (robust %.3f)  peak to peak %.1f mV' % (label, act, m('total'), m('robust'), m('pkpk')))
    print('  20 Hz-20 kHz %.3f mV rms   250 Hz-20 kHz %.3f mV rms' % (m('audio'), m('hiss')))
    print('  60 Hz %.3f  120 Hz %.3f  180 Hz %.3f  27.8 kHz %.3f mV' % (m('h60'), m('h120'), m('h180'), m('l27k')))
    print('  uV/rtHz: ' + '  '.join('%g-%gk %.2f' % (lo / 1e3, hi / 1e3, 1e6 * np.median([x['dens'][i] for x in runs]))
                                    for i, (lo, hi) in enumerate(BANDS)))
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', device)
    os.makedirs(d, exist_ok=True)
    json.dump({'device': device, 'label': label, 'date': time.strftime('%Y-%m-%d %H:%M'),
               'bands_hz': BANDS, 'runs': runs}, open(os.path.join(d, 'noise_%s.json' % label), 'w'), indent=1)

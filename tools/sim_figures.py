"""Run the amplifier simulations and write the figures and numbers the docs use.

Run from anywhere:  conda run -n spice python tools/sim_figures.py
Needs ngspice, numpy and matplotlib (all in the `spice` conda environment).

Each case is the netlist in sim/<board>/ with its .control block replaced and,
where noted, a parameter or a few lines changed. Figures go to plots/<board>/
and the numbers quoted in docs/ go to data/<board>/sim_summary.json.
Everything here is simulation; nothing is a measurement.
"""
import json
import os
import re
import subprocess
import tempfile

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SIM = os.path.join(ROOT, 'sim')
NG = os.environ.get('NGSPICE', 'ngspice')
TMP = tempfile.mkdtemp()

# chart style: categorical hues in a fixed order, one-hue ramp for ordered sweeps
CAT = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac']
RAMP = ['#a9cdf3', '#5c9fe8', '#257de0', '#12498a', '#0a2a52']
INK, INK2, GRID = '#191919', '#666666', '#e4e4e4'
plt.rcParams.update({
    'font.size': 9, 'axes.edgecolor': GRID, 'axes.labelcolor': INK, 'text.color': INK,
    'xtick.color': INK2, 'ytick.color': INK2, 'axes.grid': True, 'grid.color': GRID,
    'grid.linewidth': 0.8, 'lines.linewidth': 2, 'lines.solid_capstyle': 'round',
    'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False,
    'figure.dpi': 130, 'savefig.bbox': 'tight', 'axes.titlesize': 10,
    'axes.titleweight': 'bold', 'axes.titlelocation': 'left',
})
NOTE = 'Simulated (ngspice), not measured.'


def run(cir, control, params=None, subs=()):
    """Run sim/<cir> with its control block replaced; returns the wrdata table."""
    text = open(os.path.join(SIM, cir)).read().split('.control')[0]
    text = re.sub(r'^\.include \.\./', '.include %s/' % SIM, text, flags=re.M)
    for k, v in (params or {}).items():
        text, n = re.subn(r'^\.param %s=.*$' % k, '.param %s=%s' % (k, v), text, flags=re.M)
        assert n == 1, (cir, k)
    for a, b in subs:
        assert a in text, (cir, a)
        text = text.replace(a, b)
    out = os.path.join(TMP, 'out.txt')
    if os.path.exists(out):
        os.remove(out)
    text += '.control\nset wr_singlescale\n%s\n.endc\n.end\n' % control.replace('OUT', out)
    path = os.path.join(TMP, 'run.cir')
    open(path, 'w').write(text)
    r = subprocess.run([NG, '-b', path], capture_output=True, text=True)
    if not os.path.exists(out):
        raise RuntimeError(r.stdout[-2000:] + r.stderr[-2000:])
    return np.loadtxt(out)


def ac(cir, nodes, f0=20, f1=20000, **kw):
    """AC sweep; returns frequency and one complex array per node."""
    d = run(cir, 'ac dec 60 %g %g\nwrdata OUT %s' % (f0, f1, ' '.join('v(%s)' % n for n in nodes)), **kw)
    return d[:, 0], [d[:, 1 + 2 * i] + 1j * d[:, 2 + 2 * i] for i in range(len(nodes))]


def tran(cir, nodes, step=5e-6, t0=0.06, t1=0.08, **kw):
    """Transient; returns time and one array per node on a uniform grid."""
    vs = ' '.join(nodes)
    d = run(cir, 'tran %g %g %g %g\nlinearize %s\nwrdata OUT %s' % (step, t1, t0, step, vs, vs), **kw)
    return d[:, 0], [d[:, 1 + i] for i in range(len(nodes))]


def harmonics(t, v, f=1000.0, n=7):
    """Amplitudes of harmonics 1..n over a whole number of cycles at the end."""
    dt = t[1] - t[0]
    per = int(round(1 / f / dt))
    m = (len(v) - 1) // per * per
    seg = v[-m:] - np.mean(v[-m:])
    k = np.arange(m)
    return np.array([abs(np.sum(seg * np.exp(-2j * np.pi * h * f * dt * k))) * 2 / m
                     for h in range(1, n + 1)])


def thd(h):
    return 100 * np.sqrt(np.sum(h[1:] ** 2)) / h[0]


def db(x):
    return 20 * np.log10(np.abs(x))


def save(fig, board, name):
    fig.text(0.01, -0.02, NOTE, fontsize=7, color=INK2, ha='left', va='top')
    d = os.path.join(ROOT, 'plots', board)
    os.makedirs(d, exist_ok=True)
    fig.savefig(os.path.join(d, name))
    plt.close(fig)
    print('wrote plots/%s/%s' % (board, name))


def logf(ax):
    ax.set_xscale('log')
    ax.set_xlim(20, 20000)
    ax.set_xticks([20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000])
    ax.set_xticklabels(['20', '50', '100', '200', '500', '1k', '2k', '5k', '10k', '20k'])
    ax.set_xlabel('Frequency (Hz)')


S = {'preamp': {}, 'poweramp': {}, 'attenuator': {}}

# =====================================================================
# Preamp
# =====================================================================
PRE = 'preamp/preamp.cir'
p = S['preamp']

# bias
t, vv = tran(PRE, ['v(d1)', 'v(d2)', 'v(e3)', 'v(c4)'], params={'vin': 0})
p['bias_V'] = dict(zip(['stage1_drain', 'stage2_drain', 'follower_emitter', 'recovery_collector'],
                       [round(float(x[-1]), 2) for x in vv]))

# tone controls: whole preamp, small signal, gain pot at 5 % (clean)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
# settings are fractions of each pot's resistance, not knob rotation (the pots are audio taper)
tone = [('Bass 50 %, Treble 50 %', 0.5, 0.5), ('Bass 100 %, Treble 50 %', 1.0, 0.5),
        ('Bass 0 %, Treble 50 %', 0.0, 0.5), ('Bass 50 %, Treble 100 %', 0.5, 1.0),
        ('Bass 50 %, Treble 0 %', 0.5, 0.0)]
p['tone_dB_re_1k_centre'] = {}
ref = None
for (name, b, tr), c in zip(tone, CAT):
    f, (o,) = ac(PRE, ['out'], params={'bass': b, 'treble': tr, 'gpos': 0.05})
    g = db(o)
    if ref is None:
        ref = g[np.argmin(abs(f - 1000))]
    ax.plot(f, g - ref, color=c, label=name)
    p['tone_dB_re_1k_centre'][name] = {str(q): round(float(g[np.argmin(abs(f - q))] - ref), 1)
                                       for q in (80, 400, 1000, 3000, 6000)}
logf(ax)
ax.set_ylabel('Level relative to 1 kHz, both at 50 % (dB)')
ax.set_title('Preamp response from the guitar model to the output: tone control range')
ax.legend(ncol=3, fontsize=8, loc='upper center', bbox_to_anchor=(0.5, -0.2))
save(fig, 'preamp', 'tone_controls.png')

# bass shaping ahead of the clipping point: guitar to the stage 2 drain
fig, ax = plt.subplots(figsize=(6.4, 3.4))
f, (d2, g2) = ac(PRE, ['d2', 'g2'], params={'gpos': 0.2})
shelf = db(d2 / g2)
ax.plot(f, shelf, color=CAT[0], label='Stage 2 gain (gate to drain)')
logf(ax)
ax.set_ylabel('Gain (dB)')
ax.set_title('Stage 2: less gain in the bass, ahead of the clipping point')
ax.legend(fontsize=8)
p['stage2_gain_dB'] = {str(q): round(float(shelf[np.argmin(abs(f - q))]), 1) for q in (30, 100, 400, 1000)}
save(fig, 'preamp', 'stage2_bass_shelf.png')
f, (d1, g1) = ac(PRE, ['d1', 'g1'], params={'gpos': 0.2})
p['stage1_gain_x'] = round(float(abs(d1 / g1)[np.argmin(abs(f - 1000))]), 2)

# overdrive: waveforms at the stage 2 drain for three gain settings, 0.3 V peak in
fig, axs = plt.subplots(1, 3, figsize=(8.4, 2.9), sharey=True)
for ax, g, c in zip(axs, (0.05, 0.2, 1.0), RAMP[1::1]):
    t, (v,) = tran(PRE, ['v(d2)'], params={'gpos': g, 'vin': 0.3})
    sel = t >= t[-1] - 0.003
    ax.plot((t[sel] - t[sel][0]) * 1e3, v[sel], color=CAT[0])
    ax.set_title('Gain pot at %d %%' % round(g * 100))
    ax.set_xlabel('Time (ms)')
axs[0].set_ylabel('Stage 2 drain (V)')
fig.suptitle('Overdrive stage output, 0.3 V peak 1 kHz from the guitar model', x=0.01, ha='left',
             fontsize=10, fontweight='bold')
fig.tight_layout()
save(fig, 'preamp', 'overdrive_waveforms.png')

# harmonics against the gain setting (preamp output, tone centred, 0.3 V peak in)
gains = [0.03, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5, 0.7, 1.0]
H = []
for g in gains:
    t, (v,) = tran(PRE, ['v(out)'], params={'gpos': g, 'vin': 0.3})
    H.append(harmonics(t, v))
H = np.array(H)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
x = [g * 100 for g in gains]
for i, (name, c) in enumerate(zip(['2nd harmonic', '3rd harmonic', '4th harmonic', '5th harmonic'], CAT)):
    ax.plot(x, 100 * H[:, i + 1] / H[:, 0], color=c, marker='o', ms=4, label=name)
ax.set_xscale('log')
ax.set_xticks([3, 5, 10, 20, 30, 50, 100])
ax.set_xticklabels(['3', '5', '10', '20', '30', '50', '100'])
ax.set_xlabel('Gain pot setting (% of the signal passed to stage 2)')
ax.set_ylabel('Harmonic level (% of the fundamental)')
ax.set_title('Preamp output harmonics as the gain is turned up, 0.3 V peak in')
ax.legend(fontsize=8)
save(fig, 'preamp', 'harmonics_vs_gain.png')
p['harmonics_vs_gain'] = [{'gain_pct': round(g * 100), 'out_fund_Vpk': round(float(h[0]), 2),
                           'thd_pct': round(float(thd(h)), 1),
                           'h2_pct': round(float(100 * h[1] / h[0]), 1),
                           'h3_pct': round(float(100 * h[2] / h[0]), 1)} for g, h in zip(gains, H)]

# touch: output level against picking strength at a fixed gain setting
vins = [0.03, 0.05, 0.1, 0.2, 0.3, 0.5, 0.8]
rows = []
for v0 in vins:
    t, (v,) = tran(PRE, ['v(out)'], params={'gpos': 0.3, 'vin': v0})
    h = harmonics(t, v)
    rows.append((v0, h[0], thd(h)))
rows = np.array(rows)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.plot(rows[:, 0] * 1e3, rows[:, 1], color=CAT[0], marker='o', ms=4, label='Preamp output (fundamental)')
lin = rows[0, 1] / rows[0, 0] * rows[:, 0]
ax.plot(rows[:, 0] * 1e3, lin, color=INK2, lw=1.5, ls=(0, (6, 4)), label='No compression (straight gain)')
ax.set_xscale('log')
ax.set_yscale('log')
ax.set_xticks([30, 50, 100, 200, 300, 500, 800])
ax.set_xticklabels(['30', '50', '100', '200', '300', '500', '800'])
ax.minorticks_off()
ax.set_yticks([0.5, 1, 2, 5, 10, 20])
ax.set_yticklabels(['0.5', '1', '2', '5', '10', '20'])
ax.minorticks_off()
ax.set_xlabel('Guitar signal (mV peak, 1 kHz)')
ax.set_ylabel('Output (V peak)')
ax.set_title('Touch response with the gain pot at 30 %: harder picking compresses')
ax.legend(fontsize=8)
save(fig, 'preamp', 'touch_response.png')
p['touch_gain30'] = [{'in_mVpk': round(a * 1e3), 'out_Vpk': round(float(b), 2), 'thd_pct': round(float(c), 1),
                      'compression_dB': round(float(20 * np.log10(b / l)), 1)}
                     for (a, b, c), l in zip(rows, lin)]

# clean headroom: gain pot at 5 %, output level for the same 0.3 V peak
t, (v,) = tran(PRE, ['v(out)'], params={'gpos': 0.05, 'vin': 0.3})
h = harmonics(t, v)
p['clean_gain5'] = {'out_Vpk': round(float(h[0]), 2), 'thd_pct': round(float(thd(h)), 2)}

# recovery stage headroom: its collector's swing at the cleanest useful and at full gain
p['recovery_collector_swing_V'] = {}
for g in (0.05, 1.0):
    t, (v,) = tran(PRE, ['v(c4)'], params={'gpos': g, 'vin': 0.3})
    p['recovery_collector_swing_V']['gain %d %%' % round(g * 100)] = [round(float(v.min()), 1), round(float(v.max()), 1)]

# =====================================================================
# Power amp
# =====================================================================
PA = 'poweramp/poweramp.cir'
q = S['poweramp']
CFB = [('Cg gx 0 220u', 'Cg gx sns 220u\nRsns sns 0 0.33'), ('Rload spk 0 8', 'Rload spk sns 8')]
SPK = [('Rload spk 0 8', 'Xspk spk 0 SPEAKER8')]
SPK_CFB = [('Cg gx 0 220u', 'Cg gx sns 220u\nRsns sns 0 0.33'), ('Rload spk 0 8', 'Xspk spk sns SPEAKER8')]

# distortion against output power
vs = [0.03, 0.05, 0.1, 0.2, 0.3, 0.45, 0.6, 0.68, 0.72, 0.76, 0.85, 1.0]
rows = []
for v0 in vs:
    t, (v,) = tran(PA, ['v(spk)'], step=2e-6, t0=0.08, t1=0.1, params={'vin': v0})
    h = harmonics(t, v)
    rows.append((h[0] ** 2 / 16, thd(h), h[0]))
rows = np.array(rows)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.plot(rows[:, 0], rows[:, 1], color=CAT[0], marker='o', ms=4)
ax.set_xscale('log')
ax.set_yscale('log')
ax.set_xticks([0.1, 0.3, 1, 3, 10, 15, 30])
ax.set_xticklabels(['0.1', '0.3', '1', '3', '10', '15', '30'])
ax.minorticks_off()
ax.set_yticks([0.01, 0.03, 0.1, 0.3, 1, 3, 10])
ax.set_yticklabels(['0.01', '0.03', '0.1', '0.3', '1', '3', '10'])
ax.axvline(15, color=INK2, lw=1.5, ls=(0, (6, 4)))
ax.text(14, 5, '15 W target', ha='right', fontsize=8, color=INK2)
ax.set_xlabel('Output power into 8 ohms, from the 1 kHz fundamental (W)')
ax.set_ylabel('Total harmonic distortion (%)')
ax.set_title('Power amp: clean up to 15 W, then a sharp knee')
save(fig, 'poweramp', 'thd_vs_power.png')
q['thd_vs_power'] = [{'W': round(float(a), 2), 'thd_pct': round(float(b), 3), 'Vpk': round(float(c), 2)}
                     for a, b, c in rows]

# response and damping: resistor load, speaker model, speaker model with current feedback
fig, ax = plt.subplots(figsize=(6.4, 3.6))
cases = [('8 ohm resistor', []), ('Speaker model', SPK), ('Speaker model, current feedback', SPK_CFB)]
q['response_dB_re_400Hz'] = {}
for (name, subs), c in zip(cases, CAT):
    fr, vv = ac(PA, ['spk', 'sns'] if 'feedback' in name else ['spk'], subs=subs)
    g = db(vv[0] - vv[1]) if 'feedback' in name else db(vv[0])
    r = g[np.argmin(abs(fr - 400))]
    ax.plot(fr, g - r, color=c, label=name)
    q['response_dB_re_400Hz'][name] = {'gain_400Hz_dB': round(float(r), 1),
                                       **{str(k): round(float(g[np.argmin(abs(fr - k))] - r), 1)
                                          for k in (40, 110, 1000, 5000, 10000)}}
logf(ax)
ax.set_ylabel('Voltage across the load relative to 400 Hz (dB)')
ax.set_title('Power amp response: stiff output against current feedback')
ax.legend(fontsize=8)
save(fig, 'poweramp', 'response_and_damping.png')

# gain and output impedance from two loads
for name, subs in (('voltage_feedback', []), ('current_feedback', CFB)):
    out = []
    for rl in (8, 16):
        s2 = [(a, b.replace('sns 8', 'sns %d' % rl).replace('spk 0 8', 'spk 0 %d' % rl)) for a, b in subs] \
            or [('Rload spk 0 8', 'Rload spk 0 %d' % rl)]
        fr, vv = ac(PA, ['spk', 'sns'] if subs else ['spk'], subs=s2)
        i = np.argmin(abs(fr - 1000))
        out.append(abs(vv[0][i] - (vv[1][i] if subs else 0)))
    zo = 8 * 16 * (out[1] - out[0]) / (16 * out[0] - 8 * out[1])
    q[name] = {'gain_into_8ohm_x': round(float(out[0]), 1), 'output_impedance_ohm_1kHz': round(float(zo), 2)}

# clipping waveform
fig, ax = plt.subplots(figsize=(6.4, 3.2))
for v0, c, name in ((0.68, RAMP[1], 'Just below clipping (0.68 V in)'), (1.5, RAMP[3], 'Driven hard (1.5 V in)')):
    t, (v,) = tran(PA, ['v(spk)'], step=2e-6, t0=0.08, t1=0.1, params={'vin': v0})
    sel = t >= t[-1] - 0.002
    ax.plot((t[sel] - t[sel][0]) * 1e3, v[sel], color=c, label=name)
    if v0 == 1.5:
        q['hard_clip'] = {'peak_pos_V': round(float(v.max()), 1), 'peak_neg_V': round(float(v.min()), 1),
                          'power_W': round(float(np.mean(v[-10000:] ** 2) / 8), 1)}
ax.set_xlabel('Time (ms)')
ax.set_ylabel('Speaker voltage (V)')
ax.set_title('Power amp clipping is abrupt')
ax.legend(fontsize=8, loc='upper center', bbox_to_anchor=(0.5, -0.22), ncol=2)
save(fig, 'poweramp', 'clipping.png')

# sag
SAG = 'poweramp/poweramp_sag.cir'
fig, axs = plt.subplots(2, 1, figsize=(6.4, 4.6), sharex=True)
q['sag'] = {}
for r, c, name in ((0.01, CAT[0], 'JP2 fitted (no sag)'), (10, CAT[1], 'R37 = 10 ohm (sag)')):
    d = run(SAG, 'tran 20u 1.1 0 20u\nlinearize v(vcc) v(spk)\nwrdata OUT v(vcc) v(spk)', params={'rsag': r})
    t, rail, spk = d[:, 0], d[:, 1], d[:, 2]
    n = 50                                   # one cycle of 1 kHz at 20 us
    m = len(spk) // n * n
    env = np.abs(spk[:m]).reshape(-1, n).max(axis=1)
    axs[0].plot(t, rail, color=c, label=name)
    axs[1].plot(t[:m].reshape(-1, n)[:, 0], env, color=c, label=name)
    q['sag'][name] = {'rail_min_V': round(float(rail.min()), 1),
                      'peak_out_start_V': round(float(env[int(0.205 / 0.001)]), 1),
                      'peak_out_end_V': round(float(env[int(0.595 / 0.001)]), 1)}
axs[0].set_ylabel('Amplifier rail (V)')
axs[1].set_ylabel('Output peak (V)')
axs[1].set_xlabel('Time (s)')
axs[0].set_title('Supply sag: a loud burst from 0.2 s to 0.6 s, quiet playing either side')
axs[0].legend(fontsize=8, loc='lower right')
fig.tight_layout()
save(fig, 'poweramp', 'sag.png')

# =====================================================================
# Attenuator
# =====================================================================
a = S['attenuator']
fig, ax = plt.subplots(figsize=(6.4, 3.4))
for (name, r2), c in zip((('QUIET, LOW', '1e9'), ('QUIET, LOWER', '1.5')), CAT):
    f, (x,) = ac('attenuator/attenuator.cir', ['x'], params={'rp2': r2})
    ax.plot(f, db(x), color=c, label=name)
    a[name] = {str(k): round(float(db(x)[np.argmin(abs(f - k))]), 1) for k in (110, 400, 1000, 5000)}
logf(ax)
ax.set_ylabel('Speaker level relative to FULL (dB)')
ax.set_title('Speaker attenuator into the speaker model')
ax.legend(fontsize=8)
save(fig, 'attenuator', 'attenuation.png')

for board, d in S.items():
    path = os.path.join(ROOT, 'data', board, 'sim_summary.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(d, open(path, 'w'), indent=1)
    print('wrote data/%s/sim_summary.json' % board)

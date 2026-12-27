# Simulation results against the design goals

This document takes each goal from [design.md](design.md) and shows what the
simulations say about it.

**All of this is simulation, not measurement.** Nothing has been built. The
figures and the numbers quoted here are produced by
[tools/sim_figures.py](../tools/sim_figures.py) from the netlists in
[sim/](../sim), and the numbers are saved in `data/<board>/sim_summary.json`.
`make` regenerates them whenever a netlist or the script changes (it runs
`conda run -n spice python tools/sim_figures.py`). The tables below are typed in
from those files, last brought up to date on 27 December 2026.

## Summary

| Goal | Result | Verdict |
|---|---|---|
| About 15 W into 8 ohms | 15 W at 0.03 % distortion; clipping knee at 17 W | Met |
| Fender-style voicing | 5 dB mid scoop, 10 dB lift at 3 kHz, 14 dB and 16 dB control ranges | Met |
| Full clean power available | 0.75 V peak out at the cleanest useful gain setting; 0.70 V needed | Met, with 2 % second harmonic |
| Gradual onset of clipping | Distortion rises steadily from 1 % to 26 % over the first third of the gain range | Met |
| Asymmetric, even-harmonic distortion | Second harmonic dominates up to 20 % gain | Met at low and medium drive only |
| Compression at high levels | 4.5 dB at 500 mV, 8.5 dB at 800 mV in | Met |
| Controlled bass before overdrive | 7 dB less stage 2 gain at 30 Hz than at 1 kHz | Met |
| Recovery stage stays clean | Output peaks stay inside its swing at every gain setting | Met |
| Minimal crossover distortion | 0.005 % to 0.03 % from 30 mW to 14 W | Met in simulation; depends on bias setting |
| Moderate speaker damping | Under 0.1 ohm as built; 7.4 ohm with the current feedback option | Met as an option |
| Sag | 36 V to 29 V and 16 V to 14 V peak with the sag option | Met as an option |
| Low hum and hiss | Not simulated | Open |
| Speaker and cabinet sound | Not simulated | Open |

## How far to trust these numbers

- **The JFET model is fitted to one device**, the J201 in the Tillman build.
  It reproduces that build's bias, gain and bandwidth. Its distortion came
  out at about half the measured figure, so the real preamp will probably
  distort somewhat more, and earlier, than shown here.
- **J201s vary widely.** Another device can differ by roughly 50 % in gain.
  Each drain load has a trimmer (RV7, RV8) to restore the bias.
- **The power and driver transistor models are generic**, built from
  datasheet figures. Bias, clipping level and stability are more reliable
  than the distortion percentages. Expect 13 to 15 W clean from the real
  circuit.
- **The guitar and speaker models are typical values**, not measurements of
  the actual instrument or the Eight 15 (apart from its 6.82 ohm resistance).
- **Tone and gain settings are fractions of each pot's resistance**, not knob
  positions. The pots are audio taper, so 10 % of the resistance is roughly
  the middle of the knob's travel.

## Preamp

Operating points: stage 1 drain 8.29 V, stage 2 drain 6.56 V, follower
emitter 9.65 V, recovery collector 14.64 V.

### Voicing

![Tone control range](../plots/preamp/tone_controls.png)

Response from the guitar model to the preamp output, with the gain low enough
to be linear. Relative to 1 kHz with both controls at half resistance:

| Setting | 80 Hz | 400 Hz | 1 kHz | 3 kHz | 6 kHz |
|---|---|---|---|---|---|
| Bass 50 %, treble 50 % | -4.7 dB | -5.2 dB | 0 dB | +10.3 dB | +6.1 dB |
| Bass 100 % | -3.1 dB | -5.9 dB | -0.1 dB | +10.3 dB | +6.1 dB |
| Bass 0 % | -16.6 dB | -5.7 dB | +0.9 dB | +10.5 dB | +6.1 dB |
| Treble 100 % | -5.2 dB | -4.6 dB | +4.5 dB | +15.2 dB | +11.1 dB |
| Treble 0 % | -4.2 dB | -3.8 dB | -5.2 dB | -1.2 dB | -6.6 dB |

The scoop around 400 Hz and the rising top are the Fender signature. About
4 dB of the peak near 4 kHz is the pickup's own resonance into the 1 megohm
input. Above the peak the response falls away, which removes fizz from the
overdrive. The bass control has done most of its work by half resistance, so
most of its useful range is in the lower half.

### Bass shaping ahead of the overdrive

![Stage 2 gain against frequency](../plots/preamp/stage2_bass_shelf.png)

Stage 2's gain from its gate to its drain is 23.7 dB at 1 kHz, 19.1 dB at
100 Hz and 16.7 dB at 30 Hz. Low notes therefore drive the clipping point
less hard than high ones. The corner moves with the 1 uF source bypass
capacitor (C3): smaller is tighter, larger is fuller. Stage 1's gain is
4.34x.

### Onset and character of the overdrive

![Stage 2 waveforms at three gain settings](../plots/preamp/overdrive_waveforms.png)

The stage 2 drain for a 0.3 V peak, 1 kHz input (a firmly played single-coil
chord). At 5 % the wave is clean. At 20 % it is visibly lopsided: one half
of the wave is rounder than the other. At full gain it is close to a square wave.

![Harmonics against the gain setting](../plots/preamp/harmonics_vs_gain.png)

| Gain pot | Output (peak) | Distortion | 2nd harmonic | 3rd harmonic |
|---|---|---|---|---|
| 3 % | 0.45 V | 0.8 % | 0.8 % | 0.3 % |
| 5 % | 0.75 V | 2.2 % | 2.1 % | 0.4 % |
| 10 % | 1.49 V | 6.8 % | 6.8 % | 0.7 % |
| 20 % | 2.89 V | 16.7 % | 16.6 % | 1.3 % |
| 30 % | 3.91 V | 25.7 % | 17.8 % | 14.2 % |
| 50 % | 4.49 V | 50.1 % | 9.0 % | 46.0 % |
| 100 % | 4.45 V | 77.3 % | 17.1 % | 62.9 % |

Three things follow:

1. **The onset is gradual.** There is no step: distortion climbs steadily
   through the first third of the range.
2. **Low and medium drive is almost purely second harmonic**, which is the
   warm, asymmetric character the design aims for.
3. **Above 30 % the character changes.** Both sides clip, the third harmonic
   takes over and the output stops rising. This is the fuzzy region. The
   useful range for the target sound is 5 % to 30 %.

At 5 % the output is 0.75 V peak, a little over the 0.70 V the power amp needs
for full power. Full power is therefore available at 2.2 % distortion. A cleaner
sound is available at lower volume: 0.8 % at 3 %.

### Touch response

![Output against picking strength](../plots/preamp/touch_response.png)

With the gain pot fixed at 30 %:

| Guitar signal (peak) | Output (peak) | Distortion | Compression |
|---|---|---|---|
| 30 mV | 0.45 V | 2.5 % | 0 dB |
| 100 mV | 1.49 V | 8.5 % | 0.1 dB |
| 200 mV | 2.90 V | 17.6 % | 0.3 dB |
| 300 mV | 3.91 V | 25.7 % | 1.2 dB |
| 500 mV | 4.49 V | 49.9 % | 4.5 dB |
| 800 mV | 4.50 V | 69.7 % | 8.5 dB |

Light playing is nearly clean, a normal attack is at the edge of breakup, and
a hard attack is compressed and overdriven. Backing off the guitar's volume
control cleans the sound up in the same way. That is the touch sensitivity
the design asks for.

### Recovery stage headroom

For the same 0.3 V peak input, the recovery stage's collector swings between
13.9 V and 15.4 V with the gain pot at 5 %, and between 5.0 V and 21.9 V at
full gain, on its 24 V rail. It does not clip at any gain setting, so all the
preamp's distortion comes from the JFET stages. At full gain it is within
about 2 V of the rail.

## Power amp

### Clean power

![Distortion against output power](../plots/poweramp/thd_vs_power.png)

| Output | Distortion |
|---|---|
| 0.03 W | 0.005 % |
| 0.3 W | 0.014 % |
| 1.2 W | 0.016 % |
| 6.2 W | 0.019 % |
| 14.2 W | 0.029 % |
| 16.0 W | 0.044 % |
| 17.3 W | 1.7 % |
| 21.4 W | 12.6 % |

Distortion stays flat and low down to 30 mW, so no crossover distortion is
visible at the 25 mA idle current. Above 16 W the amplifier runs out of
supply and distortion rises almost vertically. Gain is 22.2x.

### Clipping

![Clipping waveform](../plots/poweramp/clipping.png)

Driven to twice its full-power input, the output is a flat-topped wave of
+15.3 V and -17.3 V and delivers 25 W, well over the speaker's 15 W rating.
This is why the overdrive is designed into the preamp and the master volume
is treated as the speaker's protection.

### Speaker damping

![Response into a resistor and into the speaker model](../plots/poweramp/response_and_damping.png)

As built, the output impedance is under 0.1 ohm at 1 kHz, so the speaker is
tightly controlled and the response into the speaker model is flat within
0.6 dB. With the current feedback option (shunt moved from JP5 to JP6, and
0.33 ohm fitted as R38):

| | Voltage feedback | Current feedback |
|---|---|---|
| Output impedance at 1 kHz | under 0.1 ohm | 7.4 ohm |
| Gain into 8 ohms | 22.2x | 11.6x |
| Level at the speaker resonance (110 Hz) | +0.1 dB | +4.9 dB |
| Level at 5 kHz | 0 dB | +4.5 dB |

The speaker's resonance and its rising impedance at high frequencies now
show up in the sound, as they do with a tube output stage. The gain halves,
which the preamp has the level to cover.

### Sag

![Supply and output during a loud burst](../plots/poweramp/sag.png)

A 400 ms burst driven well into clipping, with quiet playing before and
after. With the shunt off JP2, the 10 ohm resistor lets the amplifier's rail
fall from 35.4 V to 29.3 V, and the output peaks from 16.0 V to 13.8 V. The
rail recovers within about 0.15 s and the quiet signal afterwards is unchanged.
With the shunt fitted the rail does not move.

## Attenuator

![Attenuation into the speaker model](../plots/attenuator/attenuation.png)

| Setting | 110 Hz | 400 Hz | 1 kHz | 5 kHz |
|---|---|---|---|---|
| QUIET, LOW | -10.2 dB | -12.1 dB | -11.9 dB | -10.2 dB |
| QUIET, LOWER | -17.8 dB | -18.7 dB | -18.6 dB | -17.8 dB |

15 W becomes about 1 W or 0.2 W at the speaker. The load on the amplifier
never falls below 7.7 ohms. The attenuator also raises the impedance driving
the speaker, which lifts the bass resonance and the treble by 1 to 2 dB.

## Consistency checks on the design files

- `kicad/gen/check.py` confirms that every connection in both schematics
  matches the simulation netlists (27 nets on the preamp, 19 on the power
  amp), with jumpers treated as fitted.
- KiCad's electrical rules check reports no violations on either schematic.
- Both boards are routed and pass the design rule check (see PLAN.md).

## Not shown by simulation

- **Hum and hiss.** Not simulated. The Tillman stage was measured
  ([REPORT.md](../REPORT.md)), but the full preamp has far more gain.
- **The real speaker in the real cabinet.** The speaker model is generic.
- **JFET spread, temperature and bias drift.**
- **The 24 V and 12 V regulators**, power-on thump, and behaviour into a
  short circuit. There is no short-circuit protection.
- **The attenuator's heating**, and the power amp hard clipped into the
  attenuator.
- **Whether it sounds good.** That needs the amplifier, a guitar and ears.

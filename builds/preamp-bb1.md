# Preamp bb1

First breadboard build of the Discrete 15 preamp.

## Identity

| | |
|---|---|
| Board | Preamp, on solderless breadboard |
| Revision | Schematic as of 25 December 2026 (REV A) |
| Serial | bb1 |
| Built | 25 December 2026 |
| Built so far | Complete preamp: 24 V and 12 V regulators, stage 1, gain control, stage 2, tone stack, follower, recovery gain stage, master volume |
| Differences from the BOM | Parts on hand. Capacitors are low grade, about ±20 %. Drain loads are trimmers. A 100 k resistor to ground after C4 stands in for the tone stack. Treble and bass pots (RV2, RV3) are 250 k, not the 200 k in the BOM, because those were on hand; audio taper. The gain pot (RV1) is audio taper, as in the BOM |

## Photos

Taken 26 December 2026 with the complete preamp on the bench.

![Breadboard from above](photos/preamp-bb1/top.jpg)

From above. Signal runs left to right: 24 V and 12 V regulators at the
left edge, the BNC input, stage 1 and stage 2 with their blue drain
trimmers, the tone stack capacitors, the follower and the recovery stage.
Pots left to right: gain (500 k), treble and bass (250 k), master (100 k).
Channel 1 is on the BNC centre pin and channel 2 on the output.

![Breadboard from the front](photos/preamp-bb1/front.jpg)

From the front, showing the pot markings and the probe positions.

## Parts fitted that vary

JFETs are J201 type; package and source not recorded.

| Ref | Tester reading | In circuit, 2.2 k source resistor | Fitted pinch-off | Fitted zero-bias current | Fitted current-gain constant |
|---|---|---|---|---|---|
| Q1 | 0.22 mA at −0.151 V | 0.125 mA at −0.275 V | about −0.65 V | about 0.37 mA | about 0.87 mA/V² |
| Q2 | 0.23 mA at −0.159 V | 0.126 to 0.134 mA at −0.278 V (26 December; source resistor 2.2 k nominal, 2.07 k read in circuit) | −0.62 to −0.66 V | 0.40 to 0.42 mA | 0.91 to 1.09 mA/V² |
| Design model | | 0.25 mA at −0.55 V | −1.11 V | 0.95 mA | 0.77 mA/V² |

The fitted columns are a square-law fit through the two points for each
device. Two points fix the fit exactly, so there is no check on it. The
in-circuit current is the source voltage divided by a nominal 2.2 k; the
source resistors were not measured.

Q2's row was first worked from 0.326 V across an assumed 2.2 k (0.148 mA),
which gave a doubtful fit of about −1.0 V, 0.33 mA and 0.32 mA/V². The row
above uses the readings of 26 December, and now
agrees closely with Q1. The source voltage was 0.326 V on 25 December with
the drain at 8.75 V and 0.278 V on 26 December with the drain at 6.6 V; the
change is not explained.

## Settings

| Trimmer | Target | Set to | Resistance |
|---|---|---|---|
| Stage 1 drain load (RV7) | 8.3 V at the drain | Adjusted to target; reading not recorded | 19.87 k, so 29.9 k with the fixed 10 k |
| Stage 2 drain load (RV8) | 6.6 V at the drain | Adjusted to target; reading not recorded | 32.15 k, so 42.2 k with the fixed 10 k |

Trimmers measured out of circuit, wiper to the end in use, 26 December
2026.

The fixed resistors were measured in place with the power off: stage 1
drain 8.2 k and source 2.06 k, stage 2 drain 8.3 k and source 2.07 k. All
four are nominally 10 k and 2.2 k. Both stages read low by the same
amounts, which is what the parallel path through the JFET (it conducts
with no power), the other resistor and the supply rail would do, so the
parts are at their nominal values; the colour bands were checked and are
10 k and 2.2 k.

Drain currents, from the 12.05 V rail, the drain targets and the source
voltages (0.275 V and 0.278 V):

| | Nominal resistors | Resistors as read in place |
|---|---|---|
| Stage 1, drain side / source side | 0.126 / 0.125 mA | 0.134 / 0.133 mA |
| Stage 2, drain side / source side | 0.129 / 0.126 mA | 0.135 / 0.134 mA |

Either way the two sides agree and both stages run at 0.125 to 0.135 mA.

## Measurements

All on 25 December 2026.

Conditions for every signal measurement: 36 V bench supply limited to
30 mA, into the breadboard regulators. Siglent SDG1032X, sine, 1 kHz, high-Z
setting, connected to the input end of the 68 k input resistor. Siglent
SDS1202X-E with ×10 probes and the 20 MHz limit: channel 1 on the input,
channel 2 across the 100 k load after C4. Output figures are the 1 kHz
component from a least-squares fit to a stopped capture; distortion is
harmonics 2 to 10 from the same fit. Peaks are from the raw trace, about its
mean. Bright switch position not recorded.

### Regulators

Tested alone with 10 k on the 24 V rail and 22 k on the 12 V rail. Reported
good; readings not recorded. The 12 V rail later read 12.05 V with the two
stages connected.

### DC, drain loads at nominal

Before the trimmers were adjusted.

| | Stage 1 | Stage 2 | Design |
|---|---|---|---|
| Drain | 10.13 V | 8.75 V | 8.3 V, 6.6 V |
| Source | 0.275 V | 0.326 V | 0.55 V |
| Drain current (source voltage over 2.2 k) | 0.125 mA | 0.148 mA | 0.25 mA |
| Drain load (worked back from the above) | 15.4 k | 22.3 k | 15 k, 22 k |
| 12 V rail | 12.05 V | | |

### Signal, drain loads at nominal

Gain control at about a quarter of its travel:

| Input | Output | Gain | Distortion |
|---|---|---|---|
| 20 mV p-p | 58 mV p-p | 2.9 | below the noise |
| 100 mV p-p | 290 mV p-p | 2.9 | 0.3 % |
| 600 mV p-p | 1.68 V p-p | 2.8 | 1.6 % |

Output in phase with the input (+8° to +9°) at every setting in this record.
Output DC after C4: −2 mV.

Gain control centred:

| Input | Output | Gain | Distortion | 2nd | 3rd | Peaks |
|---|---|---|---|---|---|---|
| 20 mV p-p | 153 mV p-p | 7.6 | 0.8 % | 0.6 % | 0.2 % | +0.13 / −0.13 V |
| 100 mV p-p | 0.76 V p-p | 7.6 | 1.5 % | 1.5 % | 0.1 % | +0.41 / −0.43 V |
| 300 mV p-p | 2.24 V p-p | 7.5 | 4.7 % | 4.6 % | 0.4 % | +1.10 / −1.26 V |
| 600 mV p-p | 4.25 V p-p | 7.1 | 9.5 % | 9.4 % | 1.6 % | +1.96 / −2.36 V |

Gain control at maximum:

| Input | Output | Gain | Distortion | 2nd | 3rd | Peaks |
|---|---|---|---|---|---|---|
| 10 mV p-p | 0.50 V p-p | 50 | 1.4 % | 1.4 % | 0.1 % | +0.31 / −0.31 V |
| 20 mV p-p | 1.00 V p-p | 50 | 2.6 % | 2.6 % | 0.1 % | +0.54 / −0.60 V |
| 100 mV p-p | 4.74 V p-p | 47 | 14.0 % | 14.0 % | 0.4 % | +2.08 / −2.76 V |
| 300 mV p-p | 10.4 V p-p | 35 | 40 % | 40 % | 1.0 % | +3.69 / −6.95 V |
| 600 mV p-p | 12.2 V p-p | 20 | 42 % | 32 % | 16 % | +4.41 / −6.71 V |

When clipped, the 1 kHz component is larger than the raw peak-to-peak
(11.1 V at 600 mV in), as it is for any flattened wave.

### Signal, drains trimmed to 8.3 V and 6.6 V

Gain control a little below centre:

| Input | Output | Gain | Distortion | 2nd | 3rd | Peaks |
|---|---|---|---|---|---|---|
| 10 mV p-p | 0.19 V p-p | 18.9 | 0.6 % | 0.4 % | 0.2 % | +0.12 / −0.13 V |
| 20 mV p-p | 0.38 V p-p | 18.8 | 0.4 % | 0.4 % | 0.1 % | +0.22 / −0.22 V |
| 100 mV p-p | 1.86 V p-p | 18.7 | 2.4 % | 2.4 % | 0.1 % | +0.94 / −0.98 V |
| 300 mV p-p | 5.40 V p-p | 18.2 | 7.6 % | 7.6 % | 0.8 % | +2.52 / −2.92 V |
| 600 mV p-p | 9.54 V p-p | 16.0 | 14.3 % | 13.5 % | 4.6 % | +4.02 / −5.18 V |

Gain control at maximum:

| Input | Output | Gain | Distortion | 2nd | 3rd | Peaks |
|---|---|---|---|---|---|---|
| 4 mV p-p | 0.62 V p-p | 154 | 1.0 % | 0.9 % | 0.1 % | +0.42 / −0.41 V |
| 10 mV p-p | 1.54 V p-p | 154 | 2.5 % | 2.5 % | 0 % | +0.86 / −0.90 V |
| 20 mV p-p | 3.06 V p-p | 154 | 4.9 % | 4.9 % | 0.2 % | +1.57 / −1.75 V |
| 100 mV p-p | 10.9 V p-p | 110 | 20.5 % | 14.1 % | 13.4 % | +4.42 / −5.42 V |
| 300 mV p-p | 12.0 V p-p | 40 | 38 % | 15 % | 28 % | +4.66 / −5.66 V |
| 600 mV p-p | 11.9 V p-p | 20 | 47 % | 28 % | 22 % | +4.41 / −6.31 V |

Raw peak-to-peak at 100, 300 and 600 mV in: 9.8, 10.3 and 10.7 V.

With the generator off and the input left open, the output carried
roughly 0.5 V p-p of noise with the gain control a little below centre.
This was read on a coarse scale and the input was not grounded, so it is a
rough figure only.

### Tone stack

Measured after C8 into a 1 M load, which stands in for the recovery stage.
Generator connected straight to the junction of the 1 M and 68 k input
resistors, with channel 1 on the same point; 20 mV p-p in, gain control
centred. Treble capacitor 250 pF, both tone pots 250 k audio taper. Each
column is the output in decibels relative to the 1 kHz level with both
knobs centred (88 mV p-p, an overall gain of 4.4).

| Frequency | Both centred | Bass full up | Bass full down | Treble full up | Treble full down |
|---|---|---|---|---|---|
| 50 Hz | −7.7 | −4.1 | −21.6 | −7.8 | −6.4 |
| 80 Hz | −5.8 | −3.8 | −18.9 | −5.9 | −4.1 |
| 120 Hz | −5.0 | −4.3 | −15.2 | −5.8 | −3.2 |
| 200 Hz | −6.1 | −6.5 | −11.6 | −7.0 | −3.4 |
| 400 Hz | −7.8 | −8.7 | −6.3 | −6.3 | −5.5 |
| 800 Hz | −2.0 | −2.0 | −1.0 | +1.2 | −7.6 |
| 1 kHz | 0 | +0.1 | +0.7 | +3.3 | −8.0 |
| 2 kHz | +5.0 | +5.1 | +4.9 | +8.3 | −8.5 |
| 4 kHz | +7.4 | +7.6 | +7.0 | +11.1 | −8.7 |
| 6 kHz | +7.8 | +7.9 | +6.9 | +11.8 | −9.2 |
| 10 kHz | +7.3 | +7.1 | +5.6 | +11.6 | −10.9 |

Distortion was under 2 % at every point. Raw data:
`data/preamp-bb1/sweep_t50_b50_direct_gain50.json`, `…t50_b100…`,
`…t50_b0…`, `…t100_b50…`, `…t0_b50…`. The treble-down sweep was taken
before the treble pot's end wires were swapped, with the knob fully
clockwise; the supply lead was shortened and both instruments restarted
before the treble-up sweep.

Insertion loss of the stack with both knobs centred, from the gain-maximum
runs: about 12 dB at 1 kHz and 19 dB at 400 Hz (stage output about 590 mV
p-p into 100 k for 5 mV p-p in; 155 mV p-p and 62 mV p-p after the stack).

Earlier sweeps in `data/preamp-bb1/` (`sweep_t50_b50.json`, `_run2`,
`_at_c4`, `_gainmax_run3` to `_run5`) were taken with the 250 nF
capacitor fitted in error and show a flat response; `_250p` was taken
through the 6.8 k test network. They are kept as the record of the fault.

After the probe clips were reseated, full gain into the 100 k load at C4
read 118 at small signals, against 154 earlier in the day. Not explained;
the drain voltages were not rechecked.

### Tone stack with 100 k pots, 26 December 2026

Trial of 100 k audio-taper pots for bass and treble, because no 200 k or
250 k audio-taper pot is stocked in the board's pot family. Treble capacitor
changed from 250 pF to 470 pF; nothing else changed. Whole preamp, generator
at the input connector, 20 mV p-p in, output at the 56 k load, gain control
centred, master at maximum. Gain at each frequency:

| Frequency | Both centred | Bass full up | Bass full down | Treble full up | Treble full down |
|---|---|---|---|---|---|
| 50 Hz | 5.5 | 15.3 | 2.2 | 5.4 | 5.6 |
| 80 Hz | 8.2 | 18.1 | 3.3 | 8.2 | 8.4 |
| 120 Hz | 10.6 | 18.0 | 4.5 | 10.3 | 10.8 |
| 200 Hz | 12.9 | 16.2 | 6.1 | 12.9 | 13.2 |
| 400 Hz | 13.4 | 12.2 | 8.3 | 16.5 | 13.6 |
| 800 Hz | 13.0 | 11.6 | 11.5 | 28.9 | 11.9 |
| 1 kHz | 13.8 | 12.7 | 13.1 | 35.8 | 11.5 |
| 2 kHz | 18.9 | 18.5 | 18.8 | 61.3 | 11.2 |
| 4 kHz | 23.5 | 23.5 | 23.8 | 81.8 | 11.7 |
| 6 kHz | 24.8 | 24.9 | 25.0 | 87.7 | 11.6 |
| 10 kHz | 24.4 | 24.6 | 24.5 | 86.7 | 11.1 |

Distortion was 1.6 % or less at every point.

Against the 250 k pots and 250 pF above (those sweeps were taken after C8,
before the recovery stage, so levels are compared after multiplying by the
recovery stage gain of 5.0):

| | 250 k, 250 pF | 100 k, 470 pF |
|---|---|---|
| Bass control range at 80 Hz | 15.1 dB | 14.7 dB |
| Treble control range at 6 kHz | 20.9 dB | 17.6 dB |
| Gain at 6 kHz, treble full up | about 86 | 88 |
| Gain at 400 Hz, treble full up | about 10.5 | 16.5 |
| Gain at 6 kHz, treble full down | about 7.7 | 11.6 |

The bass range and the maximum treble are unchanged. The middle is about
4 dB fuller with the treble up, and the treble does not cut quite as far.
The simulation predicted the range and the treble level but not the fuller
middle; the cause is not established. "Centred" is not the same electrical
setting on two different audio-taper pots, so the centred columns of the two
tables are not directly comparable: the old pots at centre sat 4 dB below
full treble, these sit 11 dB below.

Raw data: `data/preamp-bb1/sweep_tone100k_470p_t50_b50_g50_m100_20mV.json`,
`…t50_b100…`, `…t50_b0…`, `…t100_b50…`, `…t0_b50…`, and a first centred run
at 100 mV in (`…t50_b50_g50_m100.json`, up to 4 % distortion).

### Follower (Q3), 26 December 2026

Q3 emitter 10.6 V (9.6 V predicted; the difference is this transistor's
current gain, about 380 against the 150 assumed). Measured after C10 into
22 k, which stands in for Q4's base network, treble at maximum, bass and
gain centred, 20 mV p-p in. Compared with the stack alone into 1 M at the
same settings:

| Frequency | Stack alone | After the follower | Difference |
|---|---|---|---|
| 80 Hz | 44 mV p-p | 51 mV p-p | +1.1 dB |
| 400 Hz | 42 mV p-p | 49 mV p-p | +1.2 dB |
| 1 kHz | 128 mV p-p | 143 mV p-p | +1.0 dB |
| 4 kHz | 316 mV p-p | 340 mV p-p | +0.6 dB |
| 10 kHz | 334 mV p-p | 354 mV p-p | +0.5 dB |

Raw data: `sweep_c10_22k_t100_b50_gain50.json`.

### Recovery stage (Q4) and the complete preamp, 26 December 2026

Q4 DC: base 2.7 V, emitter 2.16 V, collector 14.13 V (design 2.1 V and
14.6 V), so 1.0 mA.

Output measured at the master volume's wiper into 56 k, which stands in
for the power amp. Generator fed by BNC to the junction of the 1 M and
68 k input resistors, with channel 1 clipped to the BNC centre pin. Master at maximum; gain, treble and bass at about
centre (re-centred by eye, so not the same positions as the tone stack
table above; the scoop was 4 dB here). Channel 2 AC coupled.

Q4 alone, from a sweep at its base and a sweep at the output with no knob
moved between them: gain 5.0 to 5.1, inverting, flat from 50 Hz to 10 kHz
(4.65 simulated; 7.8 k of collector load over 1.5 k gives 5.1).

Whole preamp, 1 kHz:

| Input | Output | Gain | Distortion | 2nd | 3rd | Peaks |
|---|---|---|---|---|---|---|
| 4 mV p-p | 65 mV p-p | 16.4 | 0.9 % | 0.2 % | 0.5 % | |
| 20 mV p-p | 0.33 V p-p | 16.6 | 0.8 % | 0.7 % | 0.1 % | +0.20 / −0.23 V |
| 100 mV p-p | 1.63 V p-p | 16.4 | 4.7 % | 4.7 % | 0.2 % | +0.88 / −0.84 V |
| 300 mV p-p | 4.68 V p-p | 15.8 | 14.8 % | 14.6 % | 2.2 % | +2.65 / −2.23 V |
| 600 mV p-p | 7.55 V p-p | 12.7 | 31 % | 21 % | 21 % | +5.14 / −4.06 V |
| 1.0 V p-p | 8.39 V p-p | 8.4 | 54 % | 12 % | 48 % | +7.41 / −6.19 V |

Whole preamp against frequency, 20 mV p-p in, relative to 1 kHz: 50 Hz
−4.3 dB, 120 Hz −1.0 dB, 400 Hz −4.1 dB, 2 kHz +4.5 dB, 4 kHz +6.9 dB,
10 kHz +7.2 dB.

Raw data: `sweep_q4base_g50_t50_b50_m100.json`,
`sweep_out_56k_g50_t50_b50_m100_run2.json`,
`levels_out_56k_g50_t50_b50_m100_run2.json`. The files of the same name
without `_run2` were taken through a poor probe contact and read 12 % low
with a false roll-off above 2 kHz; they are kept as the record of that.

### Bright capacitor, 26 December 2026

220 pF from the gain pot's hot end to its wiper, fitted and then pulled
with no knob touched between the two sweeps. All four knobs centred, 56 k
load, 20 mV p-p in.

| Frequency | Without | With | Lift |
|---|---|---|---|
| 120 Hz | 43.5 mV p-p | 43.0 mV p-p | −0.1 dB |
| 400 Hz | 30.6 mV p-p | 30.8 mV p-p | +0.1 dB |
| 1 kHz | 50.3 mV p-p | 55.6 mV p-p | +0.9 dB |
| 2 kHz | 85 mV p-p | 118 mV p-p | +2.8 dB |
| 4 kHz | 113 mV p-p | 228 mV p-p | +6.1 dB |
| 6 kHz | 118 mV p-p | 305 mV p-p | +8.3 dB |
| 10 kHz | 113 mV p-p | 369 mV p-p | +10.3 dB |

Raw data: `sweep_bright_out_all_knobs_50.json`,
`sweep_bright_in_all_knobs_50.json`.

### Gain control, 26 December 2026

Complete preamp at 1 kHz, treble and bass centred, master at maximum,
bright capacitor out, 56 k load. Gain positions set by eye. Each cell is
output, then second / third harmonic.

| Gain knob | Small-signal gain | 20 mV p-p in | 100 mV p-p in | 300 mV p-p in |
|---|---|---|---|---|
| fully down | 0.006 (6 mV p-p out for 1 V p-p in) | below the noise | 1 mV p-p | 2 mV p-p |
| a quarter | 7.4 | 0.15 V p-p, 0.2 / 0.4 % | 0.73 V p-p, 1.5 / 0.1 % | 2.2 V p-p, 5.2 / 1.0 % |
| centre | 16.6 | 0.33 V p-p, 0.8 / 0.1 % | 1.65 V p-p, 5.0 / 0.4 % | 4.8 V p-p, 16 / 2.8 % |
| three quarters | 62 | 1.24 V p-p, 4.1 / 0.2 % | 6.0 V p-p, 22 / 3.2 % | 8.6 V p-p, 15 / 51 % |
| maximum | 113 | 2.25 V p-p, 7.5 / 0.3 % | 8.0 V p-p, 23 / 28 % | 8.6 V p-p, 26 / 56 % |

Fully down, the leakage is 85 dB below the gain at maximum.

Raw data: `levels_gainsweep_g0_…`, `g25`, `g50`, `g75`, `g100_t50_b50_m100.json`.

### Noise at the output, 26 December 2026

Input shorted to ground at the junction of the 1 M and 68 k, generator
lead removed from the board, 56 k load, treble and bass centred.
Channel 2 with a x1 probe, AC coupled, 250 kS/s, five captures of 0.28 s
each (`tools/bench_noise.py`).

| Gain | Master | 250 Hz to 20 kHz | 60 Hz | 180 Hz | 0.3 to 1 kHz | 2 to 5 kHz | 10 to 20 kHz |
|---|---|---|---|---|---|---|---|
| max | max | 1.7 mV rms | 2.2 mV | 0.9 mV | 7.5 uV/rtHz | 11.0 | 11.8 |
| zero | max | 1.1 mV rms | 4.4 mV | 0.7 mV | 7.4 | 6.6 | 7.5 |
| zero | zero | 1.0 mV rms | 0.09 mV | 0.14 mV | 7.8 | 8.8 | 8.0 |

The last row is the measurement's own floor: with the master at zero the
output is grounded through the pot. Narrow spikes (under 1 us, up to
100 mV, thousands a second) reach the probe whatever the preamp is doing
and force the scope onto its 50 mV range, where its floor is about
8 uV/rtHz. The spikes appeared after the scope ground clips were moved;
before that the same test read 0.1 to 0.2 mV in the audio band, which is
not understood.

Taking the floor off in quadrature, the preamp's own hiss at maximum gain
is about 4 uV/rtHz at 1 to 2 kHz and 8 uV/rtHz above 2 kHz, about 1.3 mV
rms over 250 Hz to 20 kHz. The 68 k input resistor and the measured gain
predict 3.6 and 8.

Other runs: with the generator connected as a 50 ohm termination the
27.8 kHz bench interference rose from 0.7 mV to 18 mV at the output; with
the input left open on its 1 M (broken generator lead) the output carried
70 mV rms, nearly all 60 Hz.

Raw data: `noise_out_56k_gmax_t50_b50_m100_input_shorted.json`,
`noise_shorted_g0_m100.json`, `noise_shorted_g0_m0.json`,
`noise_out_56k_gmax_t50_b50_m100.json` (generator connected).

## Findings and changes

1. **Both stages work as designed in kind.** In phase, clean second
   harmonic rising smoothly with level, and the gain control tracks.
2. **Both JFETs idle at about half the design current** with the 2.2 k
   source resistors, so with 15 k and 22 k drain loads the drains sat high
   and stage 2 clipped on one side only.
3. **Trimming the drain loads restores the bias** and brings clipping on
   both halves, but leaves the gain at 154 against 66 simulated.
4. **Cause of the excess gain: low pinch-off voltage.** Q1 fits at about
   −0.65 V against −1.11 V for the modelled device. With the drain voltage
   fixed, a lower pinch-off voltage gives more gain whatever the split
   between drain and source resistance, so a source trimmer would not
   remove it. Predicted from that: stage 1 about 7.4, stage 2 about 18,
   overall about 135.
5. **Q2's data do not agree with each other.** Its two bias points fit a
   pinch-off near −1.0 V and a low current-gain constant, which would give
   about 12 in stage 2 and about 90 overall. The measured 154 needs about 20
   in stage 2, which fits a device like Q1. One of the tester reading, the
   stage 2 source resistor value or the assumed stage 1 gain is out by 20
   to 25 %.
   *Resolved 26 December:* the stage 2 source voltage now reads 0.278 V,
   not 0.326 V. With that, Q2 fits at −0.62 to −0.66 V,
   a device like Q1, as the measured gain required.
6. **Hard overdrive is less square than simulated.** At 600 mV p-p in and
   maximum gain: 28 % second and 22 % third harmonic, against 18 % and 66 %
   simulated.
7. **One fault:** the output vanished once while the gain control was being
   turned, and was back at the next measurement. Cause not identified;
   taken to be a loose connection.

8. **The tone stack matches the simulation.** Scoop of 7.8 dB at 400 Hz
   (6.3 dB simulated), treble levelling off about 7.5 dB above 1 kHz, bass
   range of 15 dB at 80 Hz (14 dB simulated), treble range of 11 dB at
   1 kHz and 20 dB at 4 kHz (10 dB and 18 dB simulated at 1 kHz and
   3 kHz). Most of each control's range is in the lower half of its travel.
9. **Build error: 250 nF fitted for the 250 pF treble capacitor.** The
   stack then passed everything flat with about 2 to 4 dB of loss. Found by
   probing the bottom of the bass pot, which read a tenth of the stack
   input and so showed the ground leg was working.
10. **Schematic error found: three pots drawn end for end.** The treble pot
    wired to the schematic's pin numbers (pin 1 to the treble capacitor)
    cut treble when turned clockwise. The bass pot, also wired to the
    schematic, was correct. On these pots pin 3 is the clockwise end.
11. **Test set-up faults,** none in the circuit: probe clips that lost
    contact (cured by feeding the generator in by BNC), the supply switched
    off once, the scope's remote port hanging until it was restarted, and a
    6.8 k and capacitor test network on the input that rolled off from
    about 9 kHz, lower than its 560 pF should give.

12. **The follower and recovery stage work as designed.** The follower
    loads the stack more lightly than 1 M and drives the next stage without
    loss. Q4 gives 5.0 flat across the band. The output's positive peak
    limits at about +7.4 V (+7.3 V simulated). The preamp delivers the
    1.5 V p-p the power amp needs for full power from 100 mV p-p in with
    the gain control only at centre.
13. **Build error: Q4's bias resistors.** Base at 5 V and the transistor
    saturated (collector and emitter both 4.4 V) until corrected.
14. **A poor probe contact imitates a circuit fault.** Twice a probe
    reaching its node through about a megohm of contact resistance read
    10 to 15 % low and rolled off towards 10 kHz. Reseating the probe
    cured it both times.

15. **Hiss is what the input resistor predicts.** About 1.3 mV rms at the
    output with gain and master at maximum, 52 dB below the 0.5 V rms that
    drives the power amp fully.
16. **Hum on the breadboard is 2 to 4 mV at 60 Hz and enters after the gain
    control.** It does not fall when the gain is turned to zero and
    vanishes with the master at zero. Almost nothing at 120 Hz, so it is
    pickup in the open wiring (tone stack and pots), not supply ripple.
    Expect the board in its case to be far better; measure again there.

17. **The bright capacitor works as intended:** nothing below 600 Hz, +3 dB
    at 2 kHz, +6 dB at 4 kHz and +10 dB at 10 kHz with the gain at centre.
    With the audio-taper pot the lift is still rising at 10 kHz.

18. **The gain control covers clean to square wave.** Below centre the
    preamp is clean at any playing level (at most 5 % second harmonic);
    overdrive arrives between centre and three quarters, where the gain
    rises from 17 to 62; at maximum a 100 mV p-p input is clipped on both
    halves. The output limits at about 8.6 V p-p. The power amp needs
    1.5 V p-p, which a 100 mV p-p input reaches at centre.

Changes made to the design as a result (see `PLAN.md`): a 50 k trimmer in
series with 10 k for each drain load (RV7, RV8); an unfitted resistor
position R41 in series with C3, shorted by solder jumper JP12, as a gain
reduction if wanted; C3 and C5 in sockets; pins 1 and 3 exchanged on the
gain, treble and master pots (RV1, RV2, RV4) so that clockwise gives more.

## Open items

- Measure stage 1 and stage 2 gain separately, with the probe on the stage 1
  drain.
- Test more JFETs from the same batch on the tester, to see how they
  cluster.
- Repeat the noise reading with the input grounded.
- Listen through the finished preamp before deciding on any gain
  reduction.
- Listen to it. Bright capacitor at other gain settings if wanted.
- Noise again with a cleaner probe arrangement (the spikes limit the floor), and on the finished board.
- Check the pin order of a Bourns PTD901 with a meter before soldering:
  the board now assumes pin 3 is its clockwise end.
- Identify the capacitor in the input test network.
- Recheck the drain voltages and the full-gain figure.

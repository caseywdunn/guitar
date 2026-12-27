# Design: what this amplifier is, and why it is built this way

A 15 W, all-discrete, solid-state guitar combo for an 8 inch Celestion Eight 15
speaker and a Fender single-coil guitar. This document states the sound it is
meant to make, explains how the circuit works stage by stage, and records the
decisions behind it. The evidence that the design meets its goals is in
[results.md](results.md).

**Status: designed and simulated, not built.** Every number here comes from
ngspice simulation or from a datasheet. The only hardware measurements in the
repo are of the earlier single-stage Tillman preamp ([REPORT.md](../REPORT.md)),
which the JFET model is fitted to.

## The sound

### What we are going for

The sound of a small combo of the late 1960s and early 1970s, played at home
and small-room volume with a single-coil guitar:

- **A clean tone with a Fender voicing.** Scooped lower mids, a bright,
  glassy top and bass that stays tight. This comes from a Fender tone stack
  and from the pickup's own resonance, which the 1 megohm input leaves intact.
- **Breakup that arrives gradually.** Turning up the gain or digging in with
  the pick should move smoothly from clean, through a thickened "edge of
  breakup" tone, to overdrive. There should be no setting where the tone
  suddenly turns harsh.
- **Asymmetric, even-harmonic distortion at low drive.** The second harmonic
  (an octave up) is what makes mild overdrive sound warm and not buzzy.
- **Compression under the fingers.** Hard picking should get thicker more
  than it gets louder.
- **Tight overdrive.** Less bass goes into the clipping stage than comes out
  of the guitar, so chords do not turn to mud.
- **A power stage that stays out of the way**, with options to loosen it up:
  softer speaker damping and supply sag.

### What it can do, from the simulations

| Quality | What the simulation shows |
|---|---|
| Fender voicing | Mids scooped 6 dB at 400 Hz and a 10 dB lift at 3 kHz with both controls at half resistance. Bass control range 14 dB at 80 Hz; treble range 18 dB at 3 kHz. |
| Clean tone at full power | With the gain pot at 5 % the preamp delivers the 0.7 V peak the power amp needs for 15 W, at 2.3 % distortion that is almost all second harmonic. |
| Gradual breakup | Distortion rises smoothly with the gain pot: 2 % at 5 %, 7 % at 10 %, 17 % at 20 %, 27 % at 30 %. |
| Even-harmonic character | Up to 20 % on the gain pot the second harmonic is at least ten times the third. |
| Compression | At 30 % gain, a 500 mV pick attack comes out 4.5 dB quieter than straight gain would give, and an 800 mV one 8.5 dB quieter. |
| Tight bass into the overdrive | The overdrive stage has 7 dB less gain at 30 Hz than at 1 kHz. |
| Clean power | 15 W into 8 ohms at 0.03 % distortion, with no visible crossover distortion down to 30 mW. |
| Looser speaker (option) | Current feedback raises the output impedance from under 0.1 ohm to 7.4 ohms, lifting the speaker's bass resonance and treble by about 5 dB. |
| Sag (option) | A loud burst pulls the supply from 36 V to 29 V and the output peaks from 16 V to 14 V within about 0.15 s. |

### What it cannot do

- **It is not a tube amp and will not sound like a cranked one.** The format
  and tone controls resemble a Fender Champ, but there is no output
  transformer and no power-tube saturation. The power amp is clean up to its
  limit and then clips abruptly.
- **High gain settings are fuzzy, not creamy.** Above about 30 % on the gain
  pot the overdrive stage clips on both sides and the third harmonic takes
  over (48 % at half gain, 66 % at full). That is a square-wave, early
  transistor-amp or fuzz character. The sweet spot is 5 % to 30 %.
- **The clean tone is not sterile.** At playing levels the preamp always adds
  a percent or two of second harmonic. That is intended, but it is not a
  hi-fi clean.
- **Sag only works loud** unless the speaker attenuator is used, because it
  depends on the power amp drawing heavy current.
- **The overdrive belongs in the preamp.** Driving the power amp into
  clipping gives up to 25 W of harsh square wave into a 15 W speaker. The
  master volume is what protects the speaker.

## Signal path

```
Guitar -> Stage 1 (JFET, clean, 4.3x)
       -> [Insert A]
       -> GAIN pot, with BRIGHT switch
       -> Stage 2 (JFET, the overdrive stage, 15x)
       -> [Insert B]
       -> Tone stack (BASS, TREBLE; loses about 16 dB)
       -> [Insert C]
       -> Recovery follower (BJT)
       -> [Insert D]
       -> Recovery gain stage (BJT)
       -> [Insert E]
       -> MASTER pot
       -> [Insert F]
       -> Power amp (seven transistors, Class AB, 22x)
       -> 2200 uF output capacitor -> [attenuator] -> 8 ohm speaker
```

Schematics: [preamp](../kicad/preamp.pdf) and [power amp](../kicad/poweramp.pdf).

![Preamp schematic](../kicad/preamp_schematic.png)

## How the preamp works

**Stage 1** is a J201 JFET with a 1 megohm gate resistor, so the guitar sees
the same load as a tube amp input and its pickup resonance is preserved. The
source resistor is not bypassed. That gives up gain (4.3x) in exchange for
linearity and for a gain that barely depends on the individual JFET. Its job
is to lift the signal cleanly and to isolate the guitar from the gain pot.

**The gain pot** sits between the two stages, so it sets how hard stage 2 is
driven and not how loud the amp is. A 220 pF bright capacitor can be switched
across its top half; it adds treble at low settings and does nothing at full,
as on a Fender or Marshall.

**Stage 2** is the overdrive stage: another J201, with more gain (15x into
the tone stack). Three things shape how it distorts:

- Its drain idles at 6.6 V on a 12 V rail, slightly above centre, so it
  clips one side before the other. That asymmetry is the source of the
  second harmonic.
- Its source resistor is bypassed by only 1 uF, so the stage has full gain
  above about 200 Hz and less below. Bass is cut before the clipping point,
  which keeps overdrive tight.
- When driven hard its gate conducts on positive peaks, through a 47 k
  resistor. That clamps softly and shifts the bias, in the way a tube grid
  does, and it is part of the compression.

**The tone stack** is the two-knob Fender network (as in the AB763 Deluxe
Reverb normal channel) with a fixed 6.8 k mid resistor. It sits after the
overdrive, so the controls shape the distorted sound. It is driven from the
stage 2 drain (22 k), which is close to what a 12AX7 presents, so the Fender
values work unchanged.

**The recovery stage** makes up the stack's loss. A 2N3904 emitter follower
with a bootstrapped bias network presents well over 1 megohm to the stack,
which the stack needs to keep its treble range. A second 2N3904 then gives
gain and a 10 k output impedance for the master pot. It runs on 24 V so that
it stays clean whatever stage 2 does.

**The master volume** sets the level into the power amp.

## How the power amp works

![Power amp schematic](../kicad/poweramp_schematic.png)

A single-rail, capacitor-coupled Class AB amplifier in the manner of early
1970s designs:

- **Q5 (2N3906)** is the input transistor. Its base sits near half the
  supply; the feedback comes back to its emitter, which holds the output
  midpoint at half rail and sets the gain at 22x.
- **Q6 (BD139)** is the voltage amplifier. Its collector load is
  bootstrapped from the output, which lets the upper half swing close to the
  rail and is why 15 W is available from 36 V.
- **Q7 (BD139)** is the bias spreader. It is bolted to the heatsink with the
  output transistors, so the idle current tracks their temperature.
- **Q8 and Q9 (BD139, BD140)** are drivers; **Q10 and Q11 (TIP41C, TIP42C)**
  are the outputs, with 0.33 ohm emitter resistors.
- A **2200 uF capacitor** couples the output to the speaker, and a Zobel
  network keeps the amplifier stable into the speaker's inductance.

Two trimmers set it up: RV5 for the midpoint and RV6 for the idle current
(8 to 10 mV across each emitter resistor).

## Decisions and their reasons

| Decision | Reason | What was given up |
|---|---|---|
| All discrete, no op amps or ICs in the signal path | The project goal: period circuit architecture and its way of distorting | Parts count, and consistency between builds |
| JFETs for the gain stages | High input impedance, and soft, asymmetric clipping that leans to second harmonic | JFETs vary widely, so each drain resistor is selected or trimmed |
| Unbypassed source in stage 1, partly bypassed in stage 2 | Stage 1 stays clean and predictable; stage 2 gets its gain and its bass cut | Stage 1 gain is modest |
| Gain pot between the stages | It controls drive into the clipping stage directly | Noise from stage 2 is not turned down with the gain |
| Tone stack after the overdrive | The controls shape the distorted tone, and the stack's loss follows the stage that has signal to spare | Insert B allows the other order to be tried |
| Fender two-knob stack, unscaled | The classic scooped voicing with two knobs; values proven with a 22 k source | Needs a buffer after it (one extra transistor) |
| 100 k tone pots and a 470 pF treble capacitor, not 250 k and 250 pF | No 200 k or 250 k audio-taper pot is stocked in the board-mount range; measured on the breadboard, the control ranges and full-treble level are kept | About 4 dB more middle than the Fender curve, 3 dB less treble cut |
| JFET stages on 12 V, recovery on 24 V | A J201 sets its own current, so a higher rail adds no swing to the JFET stages. The recovery stage is where headroom is needed | Two regulators |
| Power amp gain of 22x | Full power from 0.7 V peak, which the preamp reaches at its cleanest setting | None of note |
| Single 36 V rail with an output capacitor | One external adapter, no mains wiring, and the period topology | Power-on thump, and a bass corner set by the capacitor (about 10 Hz) |
| External 36 V adapter | No mains voltage inside the cabinet | A regulated adapter does not sag, hence the sag resistor |
| Overdrive in the preamp, power amp kept clean | The power amp clips hard and can put 25 W into a 15 W speaker | No power-stage overdrive character |
| Sag, current feedback and inserts fitted as jumper options | Cheap to add now, and each can be tried without cutting traces | A few more parts and jumpers to get wrong |
| Attenuator on the cabinet, not the amp panel | It turns up to 25 W into heat, which must stay away from the boards | A separate assembly and longer speaker wiring |
| Two ordered two-layer boards, top side a ground plane, traces on the bottom | The unbroken plane keeps hum and instability down; bottom-only traces are easy to cut and patch. Home etching was the first plan and was dropped as the boards grew | Cost and lead time of ordered boards |

## Built-in experiments

These are on the boards so that the sound can be explored after the first
build works. Each is a jumper or a header.

| Hook | Where | What it is for |
|---|---|---|
| Insert A (JP7) | Between stage 1 and the gain control | Anything that should see the clean signal before the overdrive |
| Insert B (JP4) | Between stage 2 and the tone stack | Clipping or filtering after the overdrive, or moving the tone stack |
| Insert C (JP8) | Between the tone stack and the recovery stage | A different recovery or buffer circuit; needs a 1 M or higher input |
| Insert D (JP9) | Between the two recovery transistors | A buffered point for filters or clipping; sits at 9.6 V DC |
| Insert E (JP3) | Between the recovery stage and the master | A sag or compressor board, or an effects loop |
| Insert F (JP10) | Power amp input | An add-on built on the power amp's patch area |
| Insert G (JP11) | Power amp feedback leg to ground | Presence or a lower gain; opening it drops the gain to 1 |
| Aux power (J10) | Preamp | 36 V, 24 V, 12 V and ground for add-on boards |
| Sag (JP2, R37, C26) | Power amp supply | Remove the shunt for supply sag |
| Current feedback (JP5, JP6, R38) | Power amp feedback | Softer speaker damping |
| Test input (J9) and test load (JP1) | Preamp | Bench testing from a signal generator without the power amp |
| Test points (TP1 to TP31) | Both boards | Scope access to every stage |
| Speaker attenuator | Cabinet back frame | Running the power amp hard at low volume |

## Construction

- Two boards, [preamp](../kicad/render/preamp_3d.png) (150 x 92 mm) and
  [power amp](../kicad/render/poweramp_3d.png) (125 x 126 mm), stand behind
  the rear [amp panel](../amp_panel.svg). The pots and input jack are
  board-mounted on the preamp's front edge and hold it to the panel.
- Power comes in on the panel through a DC jack, a fuse and a switch, with a
  power light beside the switch. A Schottky
  diode in series on the power amp board blocks a reversed supply.
- The [attenuator](../attenuator.svg) mounts on the cabinet's back frame
  above the open-back port.

![Cabinet from behind](../kicad/render/cabinet_rear.png)

![Exploded view](../kicad/render/cabinet_exploded.png)

From left to right in the exploded view: amp panel with both boards, back
frame (attenuator switches at its top corner), shell, speaker and baffle.
More angles are linked from the [README](../README.md).

![Assembled panel, from inside](../kicad/render/assembly_rear.png)

### Wiring

![Wiring between the boards, panel, attenuator and speaker](wiring.svg)

Both boards are routed ([preamp bottom](../kicad/render/preamp_bottom.png),
[power amp bottom](../kicad/render/poweramp_bottom.png)) by the repo's own
router and pass the design rule check. The boards will be ordered, not etched;
the board specification is in
[PLAN.md](../PLAN.md) under "Ordered boards". Open items are listed at the end of
[results.md](results.md).

## Where things are

| Subject | File |
|---|---|
| Working notes, values and history | [PLAN.md](../PLAN.md) |
| Evidence against the goals | [results.md](results.md) |
| Netlists | [sim/](../sim) |
| Schematic and board generators | [kicad/gen/](../kicad/gen) |
| Bill of materials | [kicad/bom.csv](../kicad/bom.csv) |

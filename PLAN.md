# Project: Vintage-Style 15 W Solid-State Guitar Amplifier

## Objective

Design and build a small guitar combo amplifier with the sound and
circuit architecture of late-1960s and early-1970s amplifiers, using
discrete solid-state components. Aim for vintage clean tones, gradual
breakup, touch sensitivity, and pleasing overdrive.

Use modern, readily available transistors in traditional analog
circuit topologies. Avoid audio ICs, op-amps, DSP, and Class D
amplification.

## Design Specifications

- Output power: approximately 15 W into 8 ohms.
- Speaker: existing Celestion G8C-15 (Eight 15), 8-inch.
  Measured DC resistance is 6.82 ohms (consistent with the 8-ohm
  version; nominal rating 15 W).
- Single-channel mono amplifier.
- External isolated, regulated 36 V DC, 2–3 A power supply.
- Discrete JFET preamplifier.
- Discrete silicon BJT Class AB power amplifier.
- Capacitor-coupled speaker output.
- Passive analog tone controls.
- Open-back plywood cabinet.
- Modular construction to facilitate experimentation.

## Signal Path

Guitar input
  -> Stage 1: high-impedance JFET gain stage (clean, ~4x)
  -> Gain control (with switchable bright cap)
  -> Stage 2: JFET gain stage (the overdrive stage, ~13x)
  -> Passive tone stack (Fender two-knob type, 10–20 dB loss)
  -> Recovery stage: BJT buffer + common-emitter gain (~4–10x)
  -> Master volume
  -> Class AB power amplifier (~22x, 0.5 V RMS in for full output)
  -> Output coupling capacitor
  -> 8-ohm speaker

The gain pot sits between the two JFET stages so it sets how hard
stage 2 is driven; the tone stack is after the distortion
(Marshall-style). The preamp board should carry jumpers so the stack
can be moved ahead of stage 2 (Fender-style, tone before distortion)
for comparison.

## Preamplifier

- Input impedance: approximately 1 megohm.
- Two common-source JFET gain stages using J201 or MMBFJ201.
- Supply: split rail. The two JFET stages run on 12 V and the
  recovery stage on 24 V. A J201 with a 2.2 k source resistor idles
  at about 0.25 mA whatever the rail, so a higher rail only lifts the
  drains toward the supply without adding swing; the drain resistors
  below are centred for 12 V. The recovery stage is where the extra
  rail buys headroom. See Simulation notes.
- Select or adjust drain resistors to accommodate JFET variability
  (a 50 k trimmer in place of each drain resistor, or select on test
  for the drain voltages given below).
- Experiment with source degeneration, partial source resistor
  bypassing, and asymmetric biasing to shape overdrive.
- Initially avoid diode clipping; obtain distortion through
  overdriving the transistor stages themselves.
- Shape bass response before distortion to avoid muddy overdrive.
- Passive bass and treble controls.
- Provide sufficient gain and low enough output impedance to drive
  the power stage.

### Design basis from the Tillman stage measurements

The Tillman build (REPORT.md) measured 1.78x with Rd 6.8 k and Rs
2.2 k at Id ≈ 0.25 mA. The drain load in that measurement was
6.8 k in parallel with the 51 k output resistor and the 1 M scope
input, 5.96 k in all. Solving gain = gm·RL/(1 + gm·Rs) gives
gm ≈ 0.87 mS for this J201 at this current. The stage gains below use
that figure; a different J201 will land within roughly ±50 % of it,
which is why drains need trimming. The fitted SPICE model is in
sim/models.lib.

### Stage 1 (input, clean)

- J201, gate to ground through 1 M (sets the 1 M input impedance),
  47 k–100 k series gate-stop resistor at the jack for RF and stability.
- Rs 2.2 k, unbypassed. Rd 15 k. Gain ≈ 0.87·15/(1 + 0.87·2.2) ≈ 4.4x.
- 12 V rail. Bias target: drain at 55–70 % of the rail (8.3 V
  simulated with the fitted J201).
- Unbypassed source keeps this stage linear and makes its gain
  insensitive to the JFET's gm. It starts to round off at about
  0.8 V peak input, where the JFET approaches cutoff; this is set by
  the device and not by the rail. A Fender single coil (about 0.3 V
  peak on a chord) stays well below it.
- Output coupling cap 0.022 µF into the 500 k gain pot (−3 dB at
  14 Hz). Reduce to 4.7–10 nF (68–32 Hz) if the overdrive is muddy;
  this is the first bass-shaping point.

### Stage 2 (overdrive)

- J201, gate fed from the gain pot wiper through a 47 k gate-stop.
  The pot provides the DC gate return.
- Rs 2.2 k with a partial-bypass capacitor Cs. Rd 22 k.
  High-frequency gain ≈ gm·Rd ≈ 19x unloaded, about 17x into the
  tone stack; below the bypass corner the gain falls to ≈ 6.6x, a
  9 dB bass shelf before the clipping point. With Cs = 1 µF the
  shelf is between about 70 Hz and 210 Hz; 0.47 µF moves it to
  150–450 Hz (tighter), 4.7 µF to 15–45 Hz (fuller). This is the
  second bass-shaping point.
- 12 V rail. Bias: drain at about 55 % of the rail for symmetric
  clipping (6.6 V simulated).
  For asymmetric (even-harmonic) clipping, trim the drain toward
  40 % or 65 % of the rail and compare; the plan is to make this a
  trimmer so it can be set by ear.
- Gate conduction: when the gate swings more than about 0.6 V
  positive of the source, the gate-source junction conducts. With
  the 47 k gate-stop this clamps positive peaks softly and shifts the
  coupling-cap charge, which gives the same compression and
  "blocking" behaviour as a tube grid. The recovery time is set by
  the gate-return resistance (the pot) times the coupling cap, so
  keep the stage-1 output cap at 0.022 µF or less.
- Output coupling to the tone stack: 0.022 µF (Fender uses 0.022 µF
  here; the stack's own caps dominate the response).
- Zout ≈ Rd = 22 k, which is close to the ~28 k a 12AX7 plate
  presents to the stack, so the Fender tone-stack values transfer
  directly.

## Gain control

- 500 k audio-taper pot, wired as a volume control between stage 1
  and stage 2: top to the stage-1 coupling cap, bottom to ground,
  wiper through 47 k to the stage-2 gate.
- Bright switch: 220 pF from the pot top to the wiper, on a toggle.
  At mid-rotation this lifts treble above roughly 3 kHz; it has no
  effect at full gain, as on a Fender or Marshall. Try 100–470 pF.
- The gain pot does three jobs: it sets stage-2 drive (clean below
  roughly 10 % of the signal through, breakup from about 30 %, hard
  overdrive at full), it forms the high-pass with the stage-1 cap,
  and its resistance above the wiper is what the bright cap works
  against.

## Tone stack

Passive Fender two-knob stack (as in the AB763 Deluxe Reverb normal
channel), which gives the classic mid-scooped vintage voicing with
bass and treble only:

| Part | Value |
|---|---|
| Slope resistor | 100 k |
| Treble capacitor | 250 pF |
| Bass capacitor | 0.1 µF |
| Mid capacitor | 0.047 µF |
| Mid resistor (fixed, no pot) | 6.8 k |
| Treble pot | 200 k audio |
| Bass pot | 200 k audio |

- Insertion loss is about 10–20 dB depending on settings (least with
  both controls up). The recovery stage makes this up.
- Source impedance: driven from the stage-2 drain (≈22 k). Do not
  drive it from a buffer; the stack's response assumes a source of
  this order.
- Load impedance: the stack assumes a load of 1 M or more. This is
  the reason the recovery stage below starts with a buffer; a bare
  common-emitter BJT (Zin of 10–50 k) would collapse the stack's
  response and remove most of its treble range.
- Alternative: scale the whole stack by 1/10 (25 k pots, 10 k slope,
  2.5 nF / 1 µF / 0.47 µF, 680 ohm mid). It then wants a source of
  about 2–3 k (an emitter follower after stage 2) and tolerates a
  load of 100 k or so, so a single bootstrapped common-emitter
  recovery transistor suffices. Same response, more parts in front,
  fewer behind. Kept as the fallback.
- Fixing the mid at 6.8 k keeps the control count at two. A 10 k or
  25 k mid pot is a drop-in later if wanted.
- The Duncan Tone Stack Calculator models this exact network and is
  the quickest way to see the effect of value changes.

## Recovery stage

Two 2N3904s: an emitter follower to present a high impedance to the
stack, then a common-emitter stage for gain and a low output
impedance for the master volume and the power amplifier.

Q3, emitter follower (buffer):
- Bias divider 100 k / 100 k from the 24 V rail; divider midpoint
  to the base through 220 k; bootstrap cap 10 µF from the emitter
  back to the divider midpoint.
- Emitter resistor 10 k to ground (Ie ≈ 1 mA).
- Input impedance: the bootstrap multiplies the 220 k by roughly 20,
  and β·10 k is about 2 M, so Zin is well over 1 M. Input from the
  tone stack through 0.022 µF.

Q4, common-emitter (gain):
- From Q3's emitter through 1 µF to Q4's base.
- Base divider 220 k / 30 k from the 24 V rail for a base at about
  2.7 V.
- Emitter resistor 2.2 k total: 1.5 k unbypassed, 680 ohm bypassed
  by 22 µF. Collector resistor 10 k. Ic ≈ 0.94 mA, collector at
  about 14.6 V, which leaves roughly ±9 V of swing. (The earlier
  220 k / 15 k divider left the collector at 20 V with only 4 V of
  upward swing.)
- Gain ≈ 10 k / (1.5 k + re) ≈ 6.5x (16 dB). Moving the split of
  the 2.2 k changes the gain over roughly 4x (none bypassed) to 10x
  (1 k unbypassed) without changing bias. Start at 4–5x; see the gain
  structure below.
- Output impedance ≈ 10 k, which is fine for a 100 k master pot.
- This stage clips harder and more symmetrically than the JFETs. If
  it is to stay clean it must have headroom over stage 2's clipped
  output, which is the reason it runs on 24 V. In simulation it
  stays out of clipping with the gain pot at full.
- Output coupling 1 µF to the master pot.

Fallback (with the 1/10-scaled stack): a single 2N3904 common
emitter with a bootstrapped bias network and 1.5 k unbypassed
emitter resistor, Zin ≈ 200–300 k.

## Master volume and power amplifier interface

- Master: 100 k audio pot, wiper to the power amplifier input through
  its own coupling cap.
- Power amplifier closed-loop gain about 22x (feedback network
  22 k / 1 k), so full output (11 V RMS) needs 0.5 V RMS, 0.7 V peak.
- Power amplifier input impedance at least 22 k so the 100 k master
  works as a potentiometer rather than a variable resistor.

## Gain structure

Simulated levels (sim/preamp.cir) for a 300 mV peak, 1 kHz input
from the single-coil source model, with the gain pot passing 20 % of
the signal and the tone controls at mid-rotation (about −16 dB at
1 kHz):

| Node | Level (peak) | Comment |
|---|---|---|
| Guitar | 0.30 V | |
| Stage 1 out | 1.3 V | 4.4x, clean |
| Stage 2 in | 0.26 V | gain pot at 20 % |
| Stage 2 out | 3.8 V | 17x: at the onset of clipping |
| Tone stack out | 0.6 V | −16 dB |
| Recovery out | 3.0 V | into the master and power amp input |
| Master | 0.7 V needed for full power | master at about 23 % |

Reading the table: with the gain pot at 5 % the chain is at its
cleanest and still delivers 0.7 V peak with the master full, so full
clean power is available; at 20 % stage 2 starts to round the peaks;
at 30 % it is clipping, and at full it is driven hard. Recovery
output peaks are 1.4 V at 10 %, 4.6 V at 30 % and 6.2 V at full, all
inside the recovery stage's swing on 24 V. The master runs low and
hot pickups are handled by backing off the gain pot. Stage 2 has no
local feedback above its bypass corner, so even at low drive it adds
a percent or so of second harmonic.

## Power Amplifier

Single 36 V rail, capacitor-coupled Class AB, seven transistors, in
the manner of early-1970s designs. Netlist and tests are in
sim/poweramp.cir; it is simulated, not yet built.

Topology:

- Q1, 2N3906, input transistor. The base sits at about 15 V from a
  filtered divider; the feedback comes back to its emitter, which
  holds the output midpoint at half rail.
- Q2, BD139, voltage amplifier, with a bootstrapped collector load
  so the upper half can swing close to the rail.
- Q3, BD139, Vbe-multiplier bias spreader, bolted to the output
  heatsink for thermal tracking.
- Q4 BD139 and Q5 BD140, drivers.
- Q6 TIP41C and Q7 TIP42C, outputs, as complementary emitter
  followers with 0.33 ohm emitter resistors.

Component values:

| Part | Value | Purpose |
|---|---|---|
| Cin | 1 µF film | input coupling |
| Rfil, Cfil | 10 k, 100 µF | filters the rail feeding the input bias |
| Rb1, Rb2 | 130 k, 100 k | input bias divider (make Rb1 110 k + 50 k trimmer to set the midpoint) |
| Rc1 | 1.2 k | Q1 collector load, sets Q1 at 0.53 mA |
| Rfb, Rg, Cg | 4.7 k, 220 ohm, 220 µF | feedback, gain 22x |
| Cdom | 100 pF | compensation, Q2 collector to base |
| Rbs1, Rbs2, Cbs | 1.5 k, 1.5 k, 100 µF | bootstrapped load, Q2 at 5.4 mA |
| Rsp1, Rsp2, Csp | 2.2 k, 680 ohm + 250 ohm trimmer, 10 µF | bias spreader, about 2.5 V; the trimmer is in the base-emitter leg so an open wiper gives the lowest bias |
| Rdrv | 220 ohm | between driver emitters |
| Re6, Re7 | 0.33 ohm, 2 W | output emitter resistors |
| Rz, Cz | 10 ohm 1 W, 100 nF | Zobel network |
| Cout | 2200 µF, 35 V or more | output coupling, −3 dB at 9 Hz into 8 ohms |

Simulated performance into 8 ohms:

| Quantity | Result |
|---|---|
| Output midpoint | 18.5 V |
| Idle current in the outputs | 25 mA with the base-emitter leg at 770 ohm |
| Gain | 22.2x (26.9 dB) |
| Bandwidth (−3 dB) | 11 Hz to about 250 kHz |
| Input for full output | 0.70 V peak |
| Clean output | 15.5 V peak, 15 W, at 0.03 % THD |
| Clipping | at about 16 V peak |
| Output hard-clipped (1.5 V peak in) | 25 W into the load |
| Supply current at 15 W | 0.63 A average |
| Output transistor dissipation | about 4 W each, worst case near 10 W out |
| Input impedance | about 56 k |
| Output impedance | 0.08 ohm at 1 kHz, 0.7 ohm at 100 Hz (output capacitor) |

A 10 kHz square wave settles cleanly into 8 ohms, into the speaker
model, and into 8 ohms with 0.47 µF in parallel (about 10 % overshoot
on the rising edge and 25 % on the falling edge, no sustained
ringing). The power and driver transistor models are generic ones
built from datasheet figures, so the bias setting, clipping level and
stability hold up better than the distortion number does; expect
13–15 W clean from the real circuit.

Setting up: start with the spreader trimmer at maximum resistance
(lowest bias) on a current-limited supply, set the midpoint to half
rail, then raise the bias until each 0.33 ohm emitter resistor shows
8–10 mV (25–30 mA). The bias is sensitive: in simulation the
base-emitter leg at 820 ohm gives 5 mA, 770 ohm gives 25 mA and
700 ohm gives 127 mA.

Speaker current feedback (optional, switchable): put a 0.33 ohm
sense resistor in the speaker return and take the bottom of Rg/Cg to
the sense node in place of ground. Simulated, the output impedance
rises to 7.4 ohms, the gain into 8 ohms falls to 11.6x, and into the
speaker model the response rises 4.7 dB at the speaker resonance and
4.5 dB at 5 kHz relative to 400 Hz, as a tube output stage does. The
preamp has the spare gain to cover the lower sensitivity. A pot
between ground and the sense node makes it continuously variable.

Still to design: power-on thump suppression, output short-circuit
protection, and the heatsink (about 8 W total at 4 W per device).

## Power Supply

Use an external regulated AC/DC adapter to avoid mains wiring
inside the amplifier.

Chosen supply:

- ALITOVE 36 V, 4 A (144 W) desktop adapter.
- Center-positive 5.5 x 2.5 mm barrel connector.
- Whether its DC negative is tied to mains earth is not known, so
  the panel has an M4 earth stud wired to ground at the power input.

Power entry, on the panel and wired to the power amp board:
DC jack, 3.15 A slow-blow fuse, power switch. A 1N5404 across the
supply on the board blows the fuse if the supply is reversed.

Internal power distribution:

- 36 V rail for the power amplifier, and from the power amp board
  to the preamp board on two wires.
- On the preamp board: 220 ohm and 100 µF, then a 78L24 for the
  recovery stage's 24 V rail.
- 12 V rail for the two JFET stages from a 78L12 fed by the 24 V
  rail, followed by 220 ohm and 100 µF. The JFET stages draw about
  0.5 mA together and the whole preamp about 3 mA. The regulators
  have not been simulated or built.
- For bench work the 12 V and 24 V rails come from separate bench
  supplies with a common ground, each through an RC filter.
- Input fuse, power switch, and reverse-polarity protection.
- Reservoir and local bypass capacitors.
- Manage capacitor charging current at power-on.
- Separate signal and high-current return paths to minimize hum.

Consider optional supply sag circuitry, rather than relying on
the regulated power adapter to sag under load.

## Vintage Tonal Characteristics

Prioritize:

- Gradual onset of clipping.
- Asymmetric preamp distortion.
- Second- and higher-order harmonic content.
- Controlled bass response before overdrive.
- Moderate speaker damping.
- Compression at high signal levels.
- Natural guitar speaker frequency response.
- Open-back cabinet acoustics.
- Minimal hum, hiss, and crossover distortion.

Do not assume that vintage transistors or capacitor types are
inherently necessary for vintage sound.

## Controls

- Input
- Gain
- Bright switch
- Bass
- Treble
- Master volume
- Power switch

Optional additions:

- Discrete transistor tremolo with speed and depth controls.
- Switchable speaker current feedback.
- Adjustable supply sag.
- Spring reverb.

## Mechanical Construction

- Approximately 14 x 13 x 8-inch cabinet.
- 1/2-inch Baltic birch plywood.
- Partially open back.
- Removable metal amplifier chassis.
- Separate preamplifier, power amplifier, and optional effects boards.
- Aluminum heatsink for output transistors.
- Vintage-style grille cloth and cabinet covering.

## Reference Circuits

1. Vox Pathfinder V1011 (1966)
   - 12 W discrete solid-state guitar amplifier with 8-inch speaker.
   - Germanium output transistors and transformer-coupled driver.
   - Tonal and architectural reference only; not reproducible with
     the parts list above.
   - https://www.voxshowroom.com/us/amp/v1011_hood.html

2. John Linsley Hood, 15–20 W Class AB amplifier (1970)
   - Five-transistor, single-supply, capacitor-coupled design.
   - Particularly interesting starting point for the power stage.
   - Original supply voltage is approximately 47 V; adaptation
     to 36 V requires engineering and verification.
   - https://keith-snook.info/wireless-world-articles/Wireless-World-1970/15-20W%20Class%20AB%20Audio%20Amplifier.pdf

3. Elliott Sound Products Project 3A
   - Modernized discrete amplifier derived from a 1970s design.
   - Split-rail (±35 V), DC-coupled output. Using it here means
     re-biasing the input to half rail, bootstrapping the VAS load,
     and adding the output capacitor. Topology reference only.
   - https://sound-au.com/project3a.htm

4. Elliott Sound Products Project 27
   - Reference for guitar amplifier voicing and current feedback.
   - Not an all-discrete design.
   - https://sound-au.com/project27.htm

5. Donald Tillman's Discrete FET Guitar Preamp
   - Reference for high-impedance J201 input circuitry.
   - Built and measured; see REPORT.md.
   - https://till.com/articles/GuitarPreamp/

6. Fender AB763 Deluxe Reverb schematic
   - Source of the tone stack values.

## Next Steps

1. Evaluate candidate power amplifier topologies.
2. Develop complete component-level schematics.
3. Simulate circuits in SPICE, including transistor variability,
   thermal behavior, clipping, and reactive speaker loads.
4. Prepare a bill of materials with readily available components.
5. Prototype and test the preamp and power amplifier independently.
6. Test the power amplifier with a current-limited bench supply,
   oscilloscope, and 8-ohm, 50 W dummy load.
7. Measure frequency response, distortion, clipping behavior,
   noise, output impedance, and temperature.
8. Evaluate tonal characteristics with guitar and speaker.
9. Develop PCB layouts and mechanical construction details.

## Current Design Status

This is a preliminary design specification, not a validated
circuit. Component selections, supply voltage, and topology
remain subject to engineering analysis and simulation.

Verify the power rating of the existing speaker. If it is the
original 15 W version, initially target 10–12 W clean output
and evaluate sustained overdrive before operating at full power.

## Review notes (16 December 2026)

Issues found when reviewing the plan, in rough priority order.

1. Clean power is about 13 W, not 15 W. On a 36 V rail the output
   idles at 18 V; driver and output Vbe drops, the emitter resistors,
   and Vce(sat) take 2–3 V off each peak, so expect 15 V peak into
   8 ohms. That is fine for this speaker.
2. Clipped power can reach twice the sine rating. A square wave at
   15 V peak into 8 ohms is 28 W, nearly twice the Eight 15's rating.
   Keep most of the distortion in the preamp and treat the master
   as the thing that protects the speaker, or add a simple output
   limiter later.
3. The 12 V preamp rail leaves no headroom between the stage meant
   to clip and the stages meant to stay clean. 24 V from the 36 V
   rail costs one Zener and one transistor. See Gain structure.
   (Superseded on 23 December 2026: the JFET stages stay on 12 V
   and only the recovery stage moves to 24 V. See Simulation notes.)
4. The tone stack needs a 1 M load. The recovery stage must start
   with a buffer, or the stack must be scaled down. See Tone stack.
5. Project 3A is a split-supply, DC-coupled design and does not
   match the single-supply, capacitor-coupled spec without rework.
6. Genuine TO-92 J201s are discontinued and widely counterfeited.
   Buy MMBFJ201 (SOT-23) from a distributor and use SOT-23 to TO-92
   adapter boards, or verify any TO-92 stock by measuring Idss and
   Vgs(off).
7. The regulated adapter will not sag, and switch-mode adapters put
   switching noise on the rail. An LC or RC filter ahead of the
   preamp regulator is cheap insurance. Prefer an adapter with an
   earthed output ground (three-pin IEC inlet) so the chassis and
   guitar strings are earthed; a two-pin adapter leaves the chassis
   floating and invites touch hum.
8. Adapter inrush: a 4700 µF reservoir plus the output cap can trip
   a hiccup-mode current limit at power-on. Size the reservoir
   modestly (2200 µF is ample with a regulated input) or add an
   NTC inrush limiter.
9. Capacitor-coupled outputs thump at power-on as the output cap
   charges through the speaker. A slow-start on the amplifier's
   input bias, or a speaker relay, fixes it; worth deciding early.
10. Output transistor dissipation at full sine drive is about 4 W
    each, up to roughly 8 W each into a reactive speaker. TIP41C/42C
    on a modest heatsink with the Vbe multiplier bolted to it is
    adequate; 2N3055/MJ2955 are overkill unless wanted for period
    appearance.
11. Short-circuit protection: the adapter's current limit will not
    save the outputs. A two-transistor VI limiter is a few parts,
    or accept the risk and fuse the speaker line.

## Simulation notes (23 December 2026)

First ngspice runs, netlists in sim/. The J201 model is fitted to
the Tillman measurements and reproduces its bias (7.32 V), gain
(1.78x) and bandwidth (41 kHz against about 40 kHz measured).
Simulated distortion is about half the measured figure, so treat
simulated THD as a lower bound.

1. gm is 0.87 mS, not 0.62 mS. The earlier figure ignored the load
   on the Tillman output. Stage 1 is 4.4x and stage 2 about 17x.
2. Split rail. On 24 V the 15 k and 22 k drain resistors leave the
   drains at 84 % and 77 % of the rail, with no more swing than on
   12 V, because the JFET sets its own current. Centring them on
   24 V needs 47 k, which triples the gain of each stage. The JFET
   stages therefore run on 12 V and the recovery stage on 24 V.
3. Q4 bias. The 220 k / 15 k divider left the collector at 20 V and
   the stage clipped at 4 V of upward swing. 220 k / 30 k centres it
   at 14.6 V and it stays clean at every gain setting.
4. Source model. The target guitar is a Fender; sim/sources.lib has a
   typical single-coil source (6 k, 2.4 H, 600 pF, 250 k pots), not
   measured from the actual instrument. Into the 1 M input it peaks
   3.8 dB at 3.8 kHz.
5. Power amplifier. A seven-transistor single-rail design is in
   sim/poweramp.cir; see Power Amplifier. Simulated clean power is
   15 W, a little above the 13 W estimated in the review notes,
   because the bootstrap lets the upper half swing closer to the
   rail. Hard-clipped it delivers 25 W, so the speaker concern in
   review note 2 stands.
6. Schematics. KiCad 10 schematics are in kicad/, one project per
   board (preamp.kicad_sch and poweramp.kicad_sch, with PDFs). They
   are generated by kicad/gen/build.py, and kicad/gen/check.py
   confirms that every net matches the simulation netlists. Part
   numbers in the schematic (R1, Q5, ...) differ from the names in
   the netlists; each part carries a hidden SimRef field with its
   netlist name.
7. Tone pots. The board-mount pot range (Bourns PTD901) has no
   250 k value, so the treble and bass pots are 200 k. Simulated
   response stays within about 1.4 dB of the 250 k version at all
   nine corner and centre settings checked.

## Construction (23 December 2026)

- Two home-etched boards, toner transfer, 1.5 mm double-sided
  stock. The top (component side) is left unetched as a ground
  plane and the traces are on the bottom. Signal holes are drilled
  and countersunk on top; ground holes are drilled only, and ground
  leads are soldered to the plane on top where they can be reached.
  No solder mask.
- Controls, input jack and power entry are on the rear amp panel,
  cut from 3 mm stock (amp_panel.svg). The pots (Bourns PTD901) and
  input jack (Neutrik NMJ4HCD2) are right-angle board-mount parts
  on the front edge of the preamp board, which hangs from the panel
  by their nuts. The bright switch, power switch, fuse holder, DC
  jack and earth stud are on the panel, on wires.
- Both boards stand perpendicular to the panel, component side up,
  and pass through the 296 x 92 mm opening in the back frame. Trial
  placement (kicad/gen/pcbgen.py, unrouted): the preamp fits on
  150 x 60 mm and the power amp on 125 x 80 mm.
- Still open: the heatsink and how it is fixed, the angle brackets
  that hold the power amp board to the panel (their panel holes are
  marked but not cut), routing, and pad sizes for home etching.

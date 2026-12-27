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
- JFET variability: each drain load is 10 k in series with a 50 k
  trimmer (RV7 for stage 1, RV8 for stage 2), set for the drain
  voltages given below. See Breadboard results.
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
| Treble capacitor | 470 pF |
| Bass capacitor | 0.1 µF |
| Mid capacitor | 0.047 µF |
| Mid resistor (fixed, no pot) | 6.8 k |
| Treble pot | 100 k audio |
| Bass pot | 100 k audio |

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

Simulated levels (sim/preamp/preamp.cir) for a 300 mV peak, 1 kHz input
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
sim/poweramp/poweramp.cir; it is simulated, not yet built.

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
| Rsp1, Rsp2, Csp | 2.2 k, 620 ohm + 500 ohm trimmer, 10 µF | bias spreader, about 2.5 V; the trimmer is in the base-emitter leg so an open wiper gives the lowest bias |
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
DC jack, 3.15 A slow-blow fuse (Schurter 0001.2509, rated 300 V DC),
power switch. An SB560 Schottky diode in series on the board, after the
power terminal, blocks a reversed supply and drops about 0.5 V. (It was a
1N5404 across the supply, which relied on the 4 A adapter blowing a
3.15 A slow fuse.)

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
- Plywood, 6.12 mm thick as measured (not 1/2 inch); the finger joints in
  `cabinet.svg` are drawn 6.10 mm deep.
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
   sim/poweramp/poweramp.cir; see Power Amplifier. Simulated clean power is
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
   250 k value, so the treble and bass pots were first set at 200 k.
   Changed on 26 December 2026 to 100 k with a 470 pF treble capacitor:
   no supplier stocks a 200 k audio-taper PTD901, and the 100 k stack
   measured on the breadboard keeps the bass range (14.7 dB at 80 Hz)
   and the full-treble level, with about 4 dB more middle and 3 dB less
   treble cut (builds/preamp-bb1.md).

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
  150 x 92 mm (60 mm before the bench fixtures, insert points and marking strip were added) and the power amp on 125 x 80 mm.
- Still open: the heatsink and how it is fixed, the angle brackets (since replaced by laser-cut ribs, see "Board supports")
  that hold the power amp board to the panel (their panel holes are
  marked but not cut), routing, and pad sizes for home etching.

## Test points (24 December 2026)

Each board carries wire-loop test points (Keystone 5000 red for signals and
rails, 5001 black for ground, 1.0 mm hole; a loop of component lead does the
same job). A loop is soldered on the bottom like any signal pin and stands up
through a countersunk hole; ground loops solder straight to the top plane.
The boards have no silkscreen, so identify loops from the placement print.
DC levels are from simulation and have not been measured.

| Board | Ref | Point | Node | Expected DC |
|---|---|---|---|---|
| Preamp | TP1 | IN | input jack tip | 0 V |
| Preamp | TP2 | Q1 D | stage 1 drain | 8.3 V |
| Preamp | TP3 | GAIN W | gain pot wiper | 0 V |
| Preamp | TP4 | Q2 D | stage 2 drain | 6.6 V |
| Preamp | TP5 | TONE | tone stack output (treble wiper) | 0 V |
| Preamp | TP6 | Q3 E | follower emitter | 9.6 V |
| Preamp | TP7 | Q4 C | recovery collector | 14.6 V |
| Preamp | TP8 | OUT | master wiper, to power amp | 0 V |
| Preamp | TP9-TP11 | +36V, +24V, +12V | supply rails | 36, 24, 12 V |
| Preamp | TP12-TP14 | GND | by stage 1, tone stack, output | 0 V |
| Preamp | TP28 | Q1 S | stage 1 source | about 0.28 V |
| Preamp | TP29 | Q2 S | stage 2 source | about 0.28 V |
| Preamp | TP30 | Q4 E | recovery emitter | 2.1 V |
| Power amp | TP15 | IN | from preamp | 0 V |
| Power amp | TP16 | Q5 B | input transistor base | about 15 V |
| Power amp | TP17 | BIAS T | top of bias spreader | MID + 1.3 V |
| Power amp | TP18 | BIAS B | bottom of bias spreader | MID - 1.3 V |
| Power amp | TP19 | Q10 E | upper output emitter | MID + 8 mV |
| Power amp | TP20 | MID | output midpoint | 18 V (set with RV5) |
| Power amp | TP21 | Q11 E | lower output emitter | MID - 8 mV |
| Power amp | TP22 | SPK | after the output capacitor | 0 V |
| Power amp | TP23 | +36V | supply rail | 36 V |
| Power amp | TP24-TP26 | GND | by power entry (two) and input | 0 V |
| Power amp | TP27 | VCC | after the sag link | 36 V |
| Power amp | TP31 | Q6 B | voltage amplifier base, Q5 collector | about 0.65 V |

TP28 to TP30 were added after the breadboard build and are numbered after
the power amp's so that nothing else was renumbered. With the +12V and
drain loops they give each JFET stage's operating point on a live board,
without lifting a part: drain current = source voltage / 2.2 k, and the
drain trimmer's value = (+12V - drain) / current - 10 k. Resistance
readings in place are no use for this: with the power off the JFET still
conducts and the meter reads low (a 10 k read 8.2 k on the breadboard).
TP30 gives Q4's current, emitter voltage / 2.18 k, and its base is 0.6 V
above it.

Probing notes:

- The scope ground clip is earthed, so it goes only on a GND loop. To set
  the bias, read TP19 to TP20 with a floating multimeter (8 to 10 mV), or
  use two scope channels and subtract.
- Use the x10 probe setting. TP1, TP3 and TP5 are high-impedance nodes; a
  x1 probe (about 100 pF) rolls off the treble there, and even a x10 probe
  loads TP5 slightly.

### Bench fixtures on the preamp board

- **Test input (J9, R35 6.8 k, C25 560 p).** The input jack's switch contact
  no longer grounds the tip directly; with nothing plugged in it joins the
  tip to this network, the RC stand-in for a guitar's source impedance
  (RCGUITAR in sim/sources.lib). Clip the generator to J9 (pin 1 signal,
  pin 2 ground) with the jack empty. For normal use fit a shunt on J9, which
  grounds the unplugged input through 6.8 k. Plugging in a guitar
  disconnects the network. TP1 is for probing: with the jack empty it is the
  amplifier side of the network, so a generator clipped there bypasses the
  6.8 k and sees the 560 p.
- **Test load (JP1, R36 56 k).** A shunt on JP1 puts 56 k across the output,
  equal to the power amp input (its 130 k and 100 k bias resistors in
  parallel). Fit it only when the power amp is not connected.
- The preamp netlist used a 22 k stand-in for the power amp input. It is now
  56 k, which raises the simulated preamp gain by 1.7 dB (17.9 to 19.6 dB at
  1 kHz, gain pot at 0.2, tone controls centred). Level tables earlier in
  this plan were made with 22 k and have not been rerun.

### Files per board

Simulations, measurements and figures are kept per board: `sim/<board>/`,
`data/<board>/` and `plots/<board>/`, with `tillman`, `preamp` and
`poweramp` as the boards. Shared models stay in `sim/`.

### Board legend

There is no etched component labelling. `kicad/legend/` has a top legend per
board (outlines, references, polarity marks, test point names), written by
`pcbgen.py` at full size: `<board>_top_legend.pdf` as seen from the top, and
`<board>_top_legend_mirrored.pdf` to iron onto the bare top copper as toner.
Print at 100 % scale. The method is untried here; test adhesion on scrap.

## Power amp changes after the preamp breadboard (26 December 2026)

The preamp breadboard showed real devices sitting further from the models
than expected, so the power amp's two trimmer ranges were checked in
simulation against device spread (saturation current of each group of
transistors scaled by 0.25, 1 and 4, about -36, 0 and +36 mV of
base-emitter voltage; 10, 27 and 60 C; Q5 gain 80 to 400; supply 34 to
38 V).

- **Bias (RV6).** With 680 ohm and a 250 ohm trimmer the idle current could
  be set to 25 mA in every case where only one group was off. With the
  bias transistor and the output devices off in opposite directions it
  could not: either no more than 5 to 11 mA was available, or the lowest
  setting still gave 17 to 53 mA. Changed to **620 ohm and a 500 ohm
  trimmer** (R27, RV6), which reaches at least 40 mA and comes down to
  2.4 mA or less in all 27 cases. The cost is a coarser adjustment: about
  16 mA a turn near the target instead of 8.
- **Midpoint (RV5).** 16.8 to 19.8 V at 36 V, and half rail was inside the
  range in every case, by at least 0.9 V. Unchanged.
- **TP31 on Q6's base** (Q5's collector): that voltage over 1.2 k is Q5's
  current, so every transistor's operating point can be read live. The
  voltage amplifier's current is (VCC - BIAS T) / 3 k and the output
  stage's is read across the 0.33 ohm resistors.
- **C20 (100 pF compensation) in sockets**, as C3 and C5 on the preamp, in
  case the built amplifier rings.
- **Trimmer directions** are on both schematics: RV6 fully clockwise is
  maximum resistance and lowest bias; RV5 clockwise lowers the midpoint;
  RV7 and RV8 clockwise raise the drain voltage. From the 3296's pin order;
  check with a meter before soldering.
- **Both boards have rounded corners** concentric with their mounting
  holes: 3.5 mm on the preamp, 4.5 mm on the power amp. The power amp's
  front holes are 7.5 mm back from the front edge, so those two corners
  take the same radius without being concentric. The author's name is in
  the top marking block of both.

The power amp will not be breadboarded: an output stage on solderless
breadboard oscillates and its contacts overheat. The safeguard is this
range check and a first power-up on a current-limited supply with RV6 at
lowest bias and a resistor for a load.

## Sourcing (26 December 2026)

Supplier: Mouser for the main order. Stock, price and status for every BOM
part number are read from the Mouser and Digi-Key product APIs by
`tools/suppliers.py bom`, which writes `kicad/sourcing.csv`; re-run it on
the day of ordering. Case sizes, lead spacings and ratings were taken from
the suppliers' parameter data, and the pot part-number code from the Bourns
PTD90 data sheet (rev. 04/24).

All part numbers in the BOM were in stock at Mouser in the quantity
needed.

Changes made to match what is stocked:

| Item | Change |
|---|---|
| Tone pots RV2, RV3 | 100 k audio, with C5 470 pF (measured on the breadboard). RV2 to RV4 are now one part, PTD901-2015K-A104 |
| Gain pot RV1 | PTD901-1015K-A504. The leading 1 means 10 % tolerance; same pins as the 20 % parts |
| All four pots | 15 mm shaft, not 20 mm; the bushing is then 5 mm long, not 7 mm. Check this against the 3 mm panel, washer and nut, and the knobs |
| C19, 220 uF | No 8 mm part exists in stock at 50 V. Footprint changed to 10 mm, 5 mm pitch; C19 moved one place along its row |
| J7, DC jack | Back to Tensility 54-00402 (27 December): 48 V 10 A, hole 10.9 mm with one flat (9.8 mm across), nut inside, about 12 mm deep behind the panel. Switchcraft rates the 712A at 24 V, below the 36 V supply. Tensility is not sold by Mouser, so this one part comes from Digi-Key (839-54-00402-ND). The rest of this row is the earlier 712A choice. Tensility 54-00402 is not sold by Mouser. Now Switchcraft 712A: 5.5 x 2.5 mm, 48 V 5 A (the fuse is 3.15 A), 5/16-32 thread. The panel hole is a plain 8.0 mm round hole in place of 10.9 mm with flats (amp_panel.svg). The thread is 5.5 mm long, so 2.5 mm stands proud of the 3 mm panel for the washer and nut |
| Q9, BD140 | onsemi BD14016STU is obsolete; ST BD140-16 (same gain group) |
| J2, J3 | Phoenix 1715022 (MKDS 1,5/2, 5.00 mm), the part the footprint is drawn for |
| Electrolytics | 10 uF Wurth, 22 uF KEMET, 2200 uF Nichicon UHW (16 x 33.5 mm), 4700 uF Rubycon 50PK (18 x 40 mm, 41.5 mm seated) |

Still to check before ordering:

- **Heatsinks: changed.** Fischer SK 129 38,1 STS is sold by neither
  supplier, so the board now takes Aavid 529802B02500G (see Heatsinks and
  power amp layout).
- **Q9 pin order: checked.** The ST data sheet (rev. 5) numbers the leads
  1 base, 2 collector, 3 emitter; onsemi numbers the same case 1 emitter,
  2 collector, 3 base. Both drawings show the same physical order, emitter
  collector base from left to right facing the marked side, so the ST part
  fits the footprint drawn for the onsemi numbering. Go by position, not by
  the pin numbers in the ST sheet.
- **Q12, Q13 pin order: checked.** onsemi MMBFJ201 data sheet (rev. 5):
  1 drain, 2 source, 3 gate, as the schematic symbol has it.
- **560 pF capacitor.** The TDK part is marked not recommended for new
  designs; it is in stock.
- **Hardware is now on the BOM** (Board column `hardware`), all in stock at
  Mouser, dimensions from the makers' drawings: knobs Davies 1106WA (6 mm,
  18 teeth, matching the PTD901 knurled shaft); three Sil-Pad 400 TO-220
  pads (the TO-126 shape is not stocked, so Q7 gets a TO-220 pad); two
  Aavid 7721-9PPSG shoulder washers (the one in the series listed for M3:
  2.97 mm bore, 3.56 x 1.22 mm shoulder; it replaced the #4 size 7721-7PPSG); Samtec SS-103-T-2 socket strips for
  C3, C5 and C20; Essentra LEDCR-174 clip and ring for D2; M3 screws and
  nuts. No stand-offs: the boards sit on the ribs.
  - The LED hole in the panel went from 6.4 to 6.9 mm for this clip (6.8 to
    7.0 mm, panels up to 3.2 mm). The Lumex SSH-LX5091 fits a 6.35 mm hole
    but only panels up to 2.54 mm.
  - The rib screws are nylon M3 x 10: no stocked steel M3 x 10 was found,
    and the 9 mm rib slots rule out M3 x 12.
  - Not checked: the knob's bore depth (not dimensioned), the socket
    strip's tail diameter against the 0.8 mm holes, and the 3.56 mm
    shoulder of the washer in the transistor's tab hole (try it dry).
- **OSH Park limits.** Both boards pass KiCad's rule check set to OSH
  Park's published 2-layer limits (6 mil trace and space, 10 mil drill,
  5 mil annular ring, 15 mil to the board edge). Smallest features here:
  0.5 mm traces, 0.6 mm via drill, 0.32 mm annular ring. The project rules
  now carry the 6 mil clearance and 5 mil ring.

## Possible future directions

### Sag (noted 24 December 2026)

Three approaches:

1. **Supply sag in the power amp.** Now on the board; see "Sag and insert
   points" below. It acts only when the power amp is driven near clipping,
   so only at high master settings.
2. **Sag at any volume, with a SAG knob.** The effect has to happen before
   the master volume, and the preamp stages draw constant current, so a
   supply resistor does nothing there. It needs an envelope follower on the
   pre-master signal (rectifier, attack about 10 to 50 ms, release about 100
   to 300 ms) controlling either a gain element (LED and LDR, or a JFET
   shunt) or the supply voltage of the clipping stage. The knob sets depth.
   Roughly one op amp or two or three transistors plus about ten passives,
   and another panel hole. Best as a small add-on board inserted between the
   recovery stage output (C12) and the master pot; a later preamp revision
   could add an insert header there.
3. **Output attenuator.** Designed, not built; see "Speaker attenuator"
   below.

## Sag and insert points (24 December 2026)

Added to the boards so that later experiments need no trace cutting. None of
this has been built.

**Supply sag (power amp).** R37 (10 ohm, 10 W) feeds the amplifier rail,
now called VCC, from +36V, with C26 (4700 uF) as reservoir. A shunt on JP2
bypasses R37 for a stiff supply; remove it for sag. The preamp feed (J8)
stays on +36V. TP27 is on VCC. Simulated in sim/poweramp/poweramp_sag.cir
with a 400 ms burst driven well into clipping:

| R37 | Rail idle | after 50 ms | after 400 ms | 50 ms after burst | Peak out, start | Peak out, end |
|---|---|---|---|---|---|---|
| bypassed | 36.0 V | 36.0 V | 36.0 V | 36.0 V | +16.1 / -16.3 V | +15.9 / -16.5 V |
| 4.7 ohm | 35.7 V | 32.9 V | 32.6 V | 35.4 V | +15.7 / -16.2 V | +14.1 / -15.1 V |
| 10 ohm | 35.4 V | 31.2 V | 29.4 V | 33.3 V | +15.5 / -16.1 V | +12.3 / -13.8 V |

The amplifier stays stable and a quiet signal after the burst is within 6 %
of its level before. The midpoint follows the rail down slowly, so clipping
during the sag is somewhat asymmetric. R37 dissipates about 5 W in sustained
overdrive; mount it clear of the board. JP2's shunt carries the full supply
current (2.2 A peaks): use one rated 3 A.

**Insert points (preamp).** Each is a two-pin header in series with the
signal, with a shunt fitted for normal use:

Lettered in signal order (relettered 25 December 2026; the reference
numbers did not change). Each has a ground pin beside it:

| Insert | Header | Ground | Where | Signal there |
|---|---|---|---|---|
| A | JP7 | J14 | Preamp: stage 1's coupling capacitor to the gain control | About 15 k source, 0 V DC |
| B | JP4 | J12 | Preamp: stage 2's coupling capacitor to the tone stack | About 22 k source, 0 V DC |
| C | JP8 | J15 | Preamp: tone stack output to the recovery stage's input capacitor | High source impedance, 0 V DC |
| D | JP9 | J16 | Preamp: Q3's emitter to the capacitor into Q4 | Low source impedance, 9.6 V DC |
| E | JP3 | J13 | Preamp: recovery stage to the master volume | About 10 k source, 0 V DC |
| F | JP10 | J17 | Power amp: input, before the input capacitor | The master volume's output, 0 V DC |
| G | JP11 | J18 | Power amp: feedback leg to ground, between the 220 ohm resistor and its 220 uF capacitor | Sets the gain; about 16 V DC (my estimate from the 15 V base bias) |

- Insert C: the tone stack's output impedance is my estimate at tens to
  hundreds of kilohms depending on the controls, so an add-on there needs
  an input of 1 M or more.
- Insert D: an add-on needs its own input capacitor; its output goes into
  the existing capacitor C10.
- Insert F: the preamp-to-power-amp wires (J4 to J6) reach the same
  point, but F is a header beside the power amp's patch areas.
- Insert G: the closed-loop gain is 1 + 4.7k / (impedance of this leg).
  With the shunt out and nothing fitted the gain falls to 1 and the DC
  conditions do not move, so it is safe to open. An impedance added in
  series lowers the gain; a resistor with a capacitor across it lowers
  the gain at low frequencies only, which acts as a presence control.
  It cannot raise the gain above 22. Not simulated with an add-on.
- The feedback resistor itself is not broken out: opening that path
  removes the DC feedback and the output goes to a rail.
- J10, "Aux power": +36 V, +24 V, +12 V and ground for add-on circuits. The
  24 V and 12 V pins can supply 10 mA together: more heats R19 (0.25 W) and
  the regulators. The 12 V pin is the regulator's output, ahead of R20, so
  an add-on does not pull down the JFET stages' filtered rail.

A missing shunt on JP3 or JP4 means no sound: check them first.

**Feedback return (power amp).** JP5 (shunt fitted) returns the feedback
capacitor C19 to ground. Moving the shunt to JP6 returns it to the speaker
return instead, for current feedback; R38 in the speaker return is then
0.33 ohm 3 W rather than a wire link. With neither shunt fitted the gain
falls to one, which is safe. Simulated results for current feedback are in
the Power Amplifier section and in docs/results.md.

## Speaker attenuator (24 December 2026, designed, not built)

A switched resistive attenuator between the speaker terminal (J2) and the
speaker, so the power amp can be driven into sag and clipping at low volume.
No board change. Drawing: `attenuator.svg` (from `kicad/gen/attenuator.py`).

**Circuit.** Rs 6.8 ohm in series; Rp1 3.3 ohm across the speaker; Rp2
1.5 ohm switched in parallel with Rp1. S1 (DPDT) selects FULL or QUIET and
disconnects both ends of Rs in FULL. S2 (SPST) selects LOW or LOWER.
Simulated with the speaker model (sim/attenuator/attenuator.cir):

| Setting | Level at 400 Hz | at 110 Hz | at 5 kHz | Lowest load on the amp |
|---|---|---|---|---|
| QUIET, LOW | -12.1 dB | -10.2 dB | -10.2 dB | 9.0 ohm |
| QUIET, LOWER | -18.7 dB | -17.8 dB | -17.8 dB | 7.7 ohm |

15 W becomes about 1 W and 0.2 W. The speaker is driven from 2.2 ohm or
0.9 ohm rather than from the amp's near-zero output impedance, which lifts
the bass resonance and the treble by 1 to 2 dB.

**Heat.** Almost all the power goes into Rs: about 11 W at 15 W clean, and
an estimated 20 to 30 W with the amp hard clipped (square wave). Rs is a
50 W metal-clad resistor, Rp1 and Rp2 25 W, all on an aluminium plate.
Estimated plate temperature rise for the 240 x 62 mm plate in free air:
about 35 K at 10 W, about 85 K at 25 W. That is fine for normal playing and
too hot for sustained full clipping; for that, use a finned heatsink of
2 K/W or better in place of the plate. Estimates, not measured.

**Where.** On the cabinet, not the amp panel: the top strip of the back
frame, above the open-back port (347.9 x 75.1 mm clear). The plate stands
10 mm off the inside of the wood on four M4 screws with spacers, and the two
toggles go through the wood beside it; everything fits with 14.9 mm to
spare at the side wall and 6.6 mm above and below the plate. On the amp
panel the only free area is under the two boards, where the heat would rise
into them, and the panel is 3 mm sheet rather than metal.

**To check when buying.** Resistor body sizes on the drawing are nominal.
The toggles need a threaded bushing long enough for 6 mm wood plus a nut.
The amp's behaviour hard clipped into this load has not been simulated.

## Power light and wiring diagram (24 December 2026)

- Power light: red 5 mm LED (D2) in a panel clip, 6.9 mm hole marked ON next
  to the power switch. It is fed from the switched 36 V through R39 (15 k,
  about 2 mA) on the power amp board and wired to pads J11.
- No standby switch. On a tube amp it holds off the high voltage while the
  heaters warm up; there is nothing to warm up here. The single-rail output
  stage does thump at power-on; the cure for that is a speaker delay relay
  (a possible later addition), not a standby switch.
- Wiring between the boards, panel parts, attenuator and speaker:
  `docs/wiring.svg`, from `kicad/gen/wiring.py`.

## Ordered boards (decided 24 December 2026)

The boards have grown past what is comfortable to etch at home, so they will
be ordered and hand-stuffed. Home etching is left for a later project. The
circuit is breadboarded first, and the boards are routed and ordered only
after the values have settled.

**Specification.**

| Item | Choice | Reason |
|---|---|---|
| Layers | 2 | Through-hole audio at these frequencies gains nothing from 4 |
| Top copper | Ground pour, as few traces as possible | Keeps the solid ground plane of the etched design |
| Bottom copper | Signal and power traces, ground pour in the gaps | Traces all on one side are easy to cut and patch |
| Thickness | 1.6 mm FR-4 | Standard; stiff enough for board-mounted pots |
| Copper | 1 oz | Peak supply current is about 2 A; 2 mm power traces are ample |
| Finish | ENIG or lead-free HASL | Either; ENIG if the supplier includes it |
| Silkscreen | Both sides | Top: reference, value and polarity. Bottom: reference, connector pin names, name, version and date |
| Holes | Plated through | Parts solder from either side |

**Designed for rework.**

- Large pads and annular rings on every through-hole part (0.5 mm ring or
  more), so a part can be removed several times without lifting a pad.
- Thermal relief spokes on every ground pad.
- Signal and power traces on the bottom only, 0.5 mm or wider with 0.4 mm
  or more clearance, and none under a part body on the top side.
- Machine-pin sockets for the voicing parts C3 and C5, so they are
  changed without desoldering.
- A patch area of unconnected plated holes on each board, with GND and
  supply-rail pads beside it, for add-on circuits.
- The existing jumpers, insert points, aux power header and test points
  stay. Each insert has a third, ground pad added.
- Spare series and shunt positions (unpopulated, bridged or open by
  default) at the preamp input, between the boards, and at the power amp
  input.

**Supplier.** First choice OSH Park (US-made, two-layer boards are 1.6 mm,
1 oz, ENIG with silkscreen on both sides, accepts the KiCad board file
directly, sold in threes by area). At their per-area price the two boards
come to roughly 229 dollars for three sets (5 dollars a square inch for
three copies; 21.4 and 24.4 square inches); check the current price.
AdvancedPCB and Sunstone are the domestic alternatives to quote for boards
this size. Supplier details are from memory and need checking before
ordering.

**State.** Both boards are routed (sections below). The preamp may still
change after breadboarding; rerun `route.py preamp` when it does.

**Breadboarding.** The preamp suits a solderless breadboard. The power amp
does not: breadboard contacts are rated at about 1 A and the stray
capacitance invites oscillation. Build it on perfboard or tag strip with the
output transistors on their heatsink, and bring it up on a current-limited
bench supply.

## Power amp board, routed (24 December 2026)

`/usr/bin/python3 kicad/gen/route.py poweramp` places the board afresh,
routes it, adds the patch area, refills the zones and writes the
fabrication files. The same command gives the same board every time.

| Item | Value |
|---|---|
| Board | 125 x 126 mm, two layers, 1.6 mm, 1 oz |
| Traces | 0.5 mm signal; 1.2 mm for the supply, midpoint, emitter and speaker nets |
| Clearance | 0.4 mm or more between copper of different nets; 0.6 mm to the board edge |
| Vias | 33, 1.2 mm pad, 0.6 mm hole |
| Trace length | 1712 mm on the bottom, 414 mm on top |
| Ground | Zones on both layers, joined at every ground pad; thermal spokes |
| Patch area | 32 x 3 holes along the back edge and 7 x 5 on the side, 2.54 mm pitch |
| Files | `kicad/poweramp.kicad_pcb` (upload this to OSH Park), Gerbers and drill files in `kicad/fab/poweramp.zip` |

**Rework and prototype features on this board.**

- Pads of two-lead parts enlarged to a 0.5 mm annular ring.
- Thermal spokes on every ground pad.
- R40 (wire link) and C27 (not fitted) at the input: 1 k and 220 pF there
  make an RF filter if the amp picks up radio.
- Patch areas of 131 spare holes; GND, +36V and VCC test loops are close by.
- Silkscreen on both sides. Top: references, test point names. Bottom:
  reference and value of each part, connector pin names, name, version, date.
- Mounting holes kept clear of traces for M3 screw heads.
- Already there: test loops on every node, trimmers for midpoint and idle
  current, jumpers for sag and for current feedback.

**Checks.** KiCad's design rule check, with zones refilled and schematic
parity on: no unconnected items, no clearance, short, hole or edge errors.
What it still lists, and why each is accepted:

- 2 thin ground connections (one thermal spoke where two are asked for).
  Both are connected and carry milliamps.
- 20 footprints differ from the library: the enlarged pads.
- Mounting holes and the patch area are not in the schematic.
- Silkscreen overlaps: a few labels touch each other or a pad on the bottom
  side (the GND labels at J8 and J6, SPK_RTN at J2). Cosmetic.

**Limits.** The placement is the trial placement by circuit block, and the
router is a simple one written for this repo (a third-party autorouter
could not be installed). The traces are legal and reasonably direct, but a
hand layout would be shorter: the drivers sit about 45 mm from the output
transistors, and about 20 links cross on the top layer. Stability and hum have
not been assessed from the layout. Open the board in KiCad and look it over
before ordering. The heatsink and its mounting are still not designed, and
the board has not been checked against the real parts' dimensions (R37 and
C26 especially).

## Preamp board, routed (24 December 2026)

`/usr/bin/python3 kicad/gen/route.py preamp`. 150 x 92 mm, same board
rules as the power amp. 35 nets, 1244 mm of trace on the bottom, 184 mm on
top, 16 vias, patch area of 12 x 4 holes. The input jack and stage 1 are at
one end and the output pads at the other. Design rule check with zones
refilled and schematic parity: no unconnected items and no clearance,
short, hole or edge errors. Accepted: four single-spoke ground pads (R3,
R9, C14, TP14, all milliamps), enlarged pads differing from the library,
the jack outline and one label at the board edge on the silkscreen.

Added for rework: a ground pin beside each insert point (J12 by JP4, J13
by JP3), and socket strips called out for Q1 and Q2. The router now handles
the surface-mount J201 alternates, which have pads on the bottom only.

The layout is machine-made like the power amp's. This board has far more
gain, so look at the stage 1 gate trace (55 mm, high impedance) and the
tone-stack trace (81 mm) in KiCad before ordering.

## Parts review before breadboarding (24 December 2026)

Checked from the schematics, BOM and footprints. Stock and prices were not
checked.

**Fixed in the BOM.**

- R31, R32 (0.33 ohm): the BOM asked for 3 W in a footprint that takes a
  2 W body. They dissipate about 0.3 W; now 2 W.
- R34 (10 ohm Zobel): asked for 2 W in a 1 W footprint; now 1 W.
- C5 (250 pF): not a standard ceramic value. Use 250 pF silver mica, or
  240 or 270 pF C0G.

**To decide or check.**

- **J201 in TO-92 is discontinued by onsemi.** Decided 25 December 2026:
  use MMBFJ201 (SOT-23) soldered straight to the board at Q12 and Q13 on
  the bottom; the TO-92 positions Q1 and Q2 stay empty. Buy ten or so and
  as spares; they are not sorted, the drain trimmers take up the spread.
  The breadboard still needs two on SOT-23 to SIP adapters.
- **Bourns PTD901 pots:** resolved 26 December 2026, see Sourcing.
- **C3, C10, C12, C17 (1 uF film, 5 mm pitch):** body widths vary from
  5.5 to 8.5 mm. The footprint is 7.2 x 5.5 mm.
- **C26 (4700 uF 50 V):** 18 mm diameter exists but 22 mm is more common.
- **Regulators:** the 78L24 sees about 33 V (40 V maximum) and dissipates
  under 0.1 W. Fine. The data sheet's 100 nF ceramic capacitors are not
  fitted; the 100 uF and 10 uF electrolytics beside them normally suffice.
  The patch area can take them if a regulator oscillates.
- **R2 (68 k in series with the input)** adds hiss comparable to the
  guitar's own. It is the Fender value; halve it if the amp is noisy.

**Confirmed.** R37 (10 ohm, 10 W sag resistor): the sag simulation drops
6 V across it in hard overdrive, which is 0.6 A, smoothed by C26, so about
4 W. Within rating; it still runs hot, so stand it off the board.
Transistor and regulator pin orders against the footprints
(J201 D-S-G, MMBFJ201 1 D 2 S 3 G, 2N3904 and 2N3906 E-B-C, BD139 and BD140
E-C-B, TIP41C and TIP42C B-C-E, 78L pin 1 output, 2 ground, 3 input), as
KiCad's symbols and footprints number them, not against data sheets;
capacitor voltage ratings against their rails; all resistor values are
E24; TO-92 parts use the 2.54 mm splayed footprint, which also suits the
socket strips.

**Buying notes (25 December 2026).**

- All electrolytics are 50 V. The 220 uF feedback capacitor (C19) must be
  an 8 mm case, which at 50 V means 8 x 16 or 8 x 20 mm; most 220 uF 50 V
  parts are 10 mm and do not fit the footprint.
- Every pin header (1, 2 and 4 way) is cut from 40-way breakaway strip;
  two strips cover both boards. One bag of jumper shunts, plus one rated
  3 A for the sag jumper JP2.
- 0.33 ohm 2 W: buy three, two for R31 and R32 and one for R38 if current
  feedback is tried (it dissipates about 0.6 W at full power).
- 50 k multi-turn trimmers: buy four, one for the power amp (RV5), two for
  the preamp JFET drains (RV7, RV8), one spare.
- C5: try 220 pF and 270 pF on the breadboard against 250 pF. If 220 pF
  sounds the same it matches C2 and drops the odd value.

**Breadboard decisions (25 December 2026).**

- JFETs: MMBFJ201 on SOT-23 to SIP adapters.
- Drain resistors: a 50 k trimmer in place of R4 (15 k) and of R7 (22 k).
  Set the stage 1 drain to 8.3 V and the stage 2 drain to 6.6 V, then lift
  each trimmer out and measure it. Record the values with the device's
  Idss.
- Supply: build the 78L24 and 78L12 regulators with their capacitors on
  the breadboard and feed them 36 V, as on the board. The Tillman
  measurements showed bench-supply ripple reaching the output.
- Pass limits and bring-up order: not written yet.

**Breadboard results (25 December 2026).** Measurements of the first
breadboard preamp are in [builds/preamp-bb1.md](builds/preamp-bb1.md).
What they changed in the design:

- Each drain load is 10 k in series with a 50 k trimmer (RV7, RV8),
  adjusting from 10 k to 60 k. Both JFETs idled at about half the
  modelled current, so fixed 15 k and 22 k left the drains high.
- No sorting: the JFETs are surface-mount and soldered down. Gain varies
  with the devices; this pair gave 154x at full gain against 66x
  simulated, because of their low pinch-off voltage. A source trimmer
  would not remove that.
- Gain reduction, if wanted after listening, without a board change:
  cut solder jumper JP12 (bottom side) and fit 220 ohm to 1 k at R41, in
  series with the stage 2 bypass capacitor C3; or pull the shunt at insert
  A (JP7) and fit a resistor across it (470 k halves the maximum).
- C3 and C5 go in machine-pin sockets so their values can be changed.
- The gain, treble and master pots were drawn end for end, so they would
  have worked backwards. Pins 1 and 3 are exchanged on RV1, RV2 and RV4:
  pin 1 is the counterclockwise end. RV3 was already right.
- The tone stack measured within about 2 dB of the simulation.

**Breadboard notes.** The 3296W trimmers, TO-92 and TO-126 parts plug into
a breadboard; the PTD901 pots should, on their three pins, but that is not
checked. Splay the TO-92 leads. Keep the two
bright-switch wires and the input lead short: both are high-impedance.

## Access, wiring runs and board supports (24 December 2026)

Changes after a look at the routed layouts.

### Connectors

| Connector | Where it is now | Wire run |
|---|---|---|
| J4 / J6, signal | Facing edges of the two boards, both 13 mm behind the panel | 17 mm straight across the gap |
| J5 / J8, 36 V | Facing edges, both 30 mm behind the panel | 17 mm straight across the gap |
| J3, power in | Back edge of the power amp beside J2, wire entry at the back edge | About 85 mm from the power switch, reachable with the board on the panel |
| J2, speaker | Back corner of the power amp, wire entry at the back edge | Straight into the cabinet |
| J11, power light | Power amp, 36 mm behind the panel | 9 mm sideways from the light |
| SW1 pads, bright | Preamp, front edge | 6 mm sideways from the switch |

- The panel's power parts, left to right: power switch, light, fuse, DC
  jack, earth stud. The jack is at the right-hand end beside the earth
  stud, and the supply wire still runs one way: jack, fuse, switch, then
  back to J3. The light's two wires to J11 are about 50 mm long.
- C23 no longer sits between J2 and the back edge. TP27 moved off JP2.
- The patch area stays 6 mm from every connector, jumper and trimmer, off
  the board title, and out from under the panel parts. The power amp has
  two fixed areas (see "Heatsinks and power amp layout"); the preamp has
  12 x 3 near its back edge.
- J2 and J3 are the same part side by side. Swapping the plugs' wires
  would put 36 V on the speaker; they need clear top labels.
- The link pads J4, J5, J6, J8 sit over ribs B and C. The rib top is 5 mm
  below the board there, so trimmed leads clear it, but solder those wires
  before the board goes on the ribs, or from the top.
- The wire-entry side of the terminal blocks is taken from the footprint
  outline. Check it against a real Phoenix MKDS 1,5/2 before ordering.
- Still close: TP1 on the preamp touches the input jack's outline, TP10 is
  0.4 mm from C4.

### Board supports

Four laser-cut ribs replace the angle brackets (`brackets.svg`, drawn by
`kicad/gen/brackets.py`; the panel slots and holes are in `amp_panel.svg`).

- 3 mm sheet, the same stock as the panel. Each rib stands on edge under a
  board: two tabs through the panel and one M3 screw into a captive nut.
- Power amp: ribs A and B under the two side edges, a board screw at the
  front and back of each (front holes moved to 7.5 mm from the panel edge).
- Preamp: the pots and jack hold the front; ribs C and D carry the two new
  holes in the rear corners, so the back of the board no longer hangs.
- Hardware: 10 M3 x 10 screws and 10 M3 nuts.
- Not checked on real parts: slot fit depends on the sheet's true thickness
  and the cutter's kerf (0.127 mm assumed, as in `cabinet.svg`). Cut one
  rib and one slot as a test first.

### Heatsinks and power amp layout

Two Aavid (Boyd) 529802B02500G heatsinks, one per output transistor,
soldered to the board by their two pins. They replaced the Fischer SK 129
38,1 STS on 26 December 2026, which neither Mouser nor Digi-Key sells; the
two have the same envelope and pin spacing.

| | |
|---|---|
| Size | 41.91 x 25.40 mm on the board, 38.10 mm tall; centre web 1.57 mm thick |
| Thermal resistance | 3.7 K/W in still air (Boyd catalogue and Digi-Key listing) |
| Load | about 4 W each at worst-case sine drive |
| Estimated rise | about 15 K on the heatsink; junction near 67 C in a 40 C cabinet, with 1.9 K/W junction to case and about 1 K/W for the insulator |
| Fit | 38 mm above the board; the panel opening leaves 52 mm |

- Q11 (TIP42C) bolts to the web of heatsink HS1, Q10 (TIP41C) to HS2.
- Q7, the bias transistor, bolts to the other face of HS2's web, behind
  Q10, so one screw can pass through both and it follows Q10's temperature.
- Each transistor needs an insulating pad and bush: the two heatsinks'
  pins are soldered to unconnected pads, but Q7 and Q10 share one.
- Footprint: `amp.pretty/Heatsink_Aavid_529802_42x25mm_2xDrill2.7mm`, the
  outline of KiCad's Fischer SK 129 footprint with the pin holes opened to
  2.7 mm (the catalogue asks for 2.67 mm for the 2.36 mm pins). The
  transistor rows are set from the 1.57 mm web and the KiCad transistor
  outlines plus 0.2 mm for the pad; leads may need a slight bend. Not
  checked on real parts.
- The web has a device hole 3.17 mm in diameter, 18.29 mm above the board
  (Boyd catalogue, page 56). The catalogue drawing does not dimension the
  pins as centred on the body; they are drawn so.
- The taller 529902B02500G (50.8 mm) has the same base and would lower the
  rise, with under 2 mm to spare through the panel opening.

The board grew from 125 x 80 to 125 x 110 mm to take them (95 mm at first,
then 110 mm to open up the spacing, and 126 mm on 26 December 2026 for the
stage boxes described below). It cannot grow wider: the two boards
and the 10 mm gap between them take 285 mm of the 296 mm cabinet opening.

- Heatsink spacing: 12 mm from the emitter resistors R31 and R32, 11.5 mm
  from the sag resistor R37, 5.9 mm between the two heatsinks, 1.1 mm from
  the corner of J3, about 7 mm from the back patch area and 3.7 mm from the
  board edge. The blocks were respaced on 26 December 2026 so the boxes
  have even gaps and room for part references, which moved the heatsinks
  6.3 mm back and 1 mm right in all.
- In the cabinet the heatsink tops are 39 mm below the underside of the
  speaker magnet and the heatsinks reach 1 mm under its back edge (they were
  17 mm clear of it before the board grew). The board's front edge reaches
  17 mm under the magnet, 77 mm below it. The preamp, 92 mm deep, stops 17 mm short of the
  magnet's back. From the cabinet model, not measured.
- **Ground joins (26 December 2026).** Ground pads join the ground copper
  through four spokes. Tracks run close to a ground pad used to cut spokes
  away (eight pads were left with one spoke on a layer), so the router now
  charges for running within 1.3 mm of a ground pad, and none are cut. The
  ground pads of parts on the heavy-current nets (Q11, C26, D1, R38, the
  power terminal J3 and the power link pads J8 and J5, and the preamp's
  auxiliary power header J10) join the copper solidly instead; they take
  more heat to solder.
- **Values inside, references outside (26 December 2026).** On the top, each
  resistor's and unpolarised capacitor's value is printed inside its
  outline, where it guides assembly and is then covered; its reference is
  printed beside it, so it can be read for probing on a built board.
  Electrolytics' values, and transistors' and regulators' part numbers,
  are printed in small text against the reference where there is room
  (`silk.attach_numbers`); failing that they go in the nearest clear
  place in the same block with a lead line to the part (C24 on the power
  amp), or are left off (C23's 100n). This small text is 0.8 mm tall with
  a 0.13 mm stroke, the project's minimum; at that size the values of the
  5 mm ceramic capacitors no longer fit between their pads and are printed
  outside. D1's part number is inside its outline. All values
  remain on the bottom and the legend.
  Rows of parts are 2.3 mm apart to leave a line for references, which is
  why the boards grew to 150 x 92 and 125 x 126 mm. A ground pad that
  routing leaves short of spokes is given a solid join automatically
  (Q9 pin 2 on the power amp).
- **Silkscreen collisions (26 December 2026).** `kicad/gen/silk.py` checks
  every label on both sides against pads, holes, vias, other labels,
  silkscreen lines (boxes, arrows and part outlines) and the board edge,
  and on the top against lying under another part. `route.py` runs it
  after routing and moves each colliding part or pin name the shortest
  distance that clears it; titles, arrows and boxes stay put. Both boards
  report no collisions. `/usr/bin/python3 silk.py <board>` reports,
  `silk.py <board> fix` repairs a board in place.
- **Stage boxes and signal arrows (26 December 2026).** On both boards each
  part of the circuit sits in its own box on the top silkscreen, with its
  name, and arrows between the boxes show the signal path. Preamp: STAGE 1,
  STAGE 2, TONE STACK, FOLLOWER, GAIN STAGE, SUPPLY. Power amp: SUPPLY,
  INPUT AND FEEDBACK, VOLTAGE AMP BIAS DRIVERS, OUTPUT STAGE, EMITTER
  RESISTORS, SPEAKER OUTPUT, SAG RESISTOR. Inserts A to F and their ground
  pins stand in the gaps between boxes, beside the arrow they interrupt;
  insert G stays inside the input box because it is in the feedback leg,
  not the signal path. The boxes come from `blocks` and named groups in
  `kicad/gen/layout.py`, the arrows from `arrows`.
- **Two typefaces.** The explaining layer (box names, the control names
  MASTER, BASS, TREBLE and GAIN behind the pots, the board name) is in
  bold Liberation Sans with thick rounded boxes and solid arrows; part
  references, values and test point names stay in KiCad's stroke font.
  Each insert lies along the signal, turned so each pin is nearer what it
  connects to. Arrows run from box edge to box edge, with one from the
  input jack into stage 1; on the power amp the voltage amp's arrow drops
  to the output stage on the right of the emitter resistors so the path
  does not cross itself. The preamp's supply sits under the gain stage,
  beside the power link, and its patch area is 16 x 8 holes behind stage 2
  (128 holes, was 124 along the back). The power amp's name, serial box and
  check boxes run along its front edge. The router keeps vias out from
  under titles, arrows and box lines, and part labels keep off vias. Magnet as
  measured: 85 mm across, back 83 mm from the mounting face, taken as the
  face against the baffle.

- C24 (2200 uF) moved to the front corner, just behind the light and earth
  stud; C26 (sag reservoir) sits behind it. Both are away from the
  heatsinks and the sag resistor.
- Patch areas: 32 x 3 holes along the back edge behind the heatsinks, and
  7 x 5 on the side between the capacitors and the terminals. 131 holes.
- Rail holes: in each patch area some columns are square pads tied to a
  rail and labelled on both sides. Back area: two columns of GND, one of
  +36V (before the sag resistor) and one of VCC (after it). Side area: one
  column of GND and one of VCC. Preamp area (16 x 8, 128 holes, behind stage 2): two columns of GND, one of +12V and one of +24V. The router connects them like any other pad.
- J2 and J3 stay together at the back edge.
- Parts that are not in the schematics (heatsinks, insulating pads, bushes,
  screws, nuts, knobs, sockets, LED clip, jumper shunts) are kept by hand in
  `kicad/extras.csv` and merged into `kicad/bom.csv` by `bom.py`. Its
  "Order at least" column sets a floor on the order quantity: 100 for the
  shunts (11 fitted per amp).

### Name and board markings

The amp is the **Discrete 15**. The name is on the panel (upper left, inside
the cabinet opening) and on both boards.

Top silkscreen of each board, from `pcbgen.py` (positions in `layout.py`,
key `marks`):

- Name in bold, with the board's function, revision and date under it:
  `PREAMP  REV A  2026-12-25`.
- An outlined box, 45 x 7.5 mm, marked S/N, for a printed serial number
  label (a 1/4 inch label is 6.35 mm tall).
- Two solid 6.35 mm squares, captioned BUILT and TEST, to mark with a pen.
- The preamp carries all of this in a 12 mm strip along its back edge, which
  is why the board grew from 70 to 76 mm deep. On the power amp the name and
  serial box sit in front of the heatsinks and the two squares are beside
  the small patch area.

The bottom silkscreen repeats the name, board, revision, author and date in
one line, mirrored, so the board can be identified from either side.

The power amp's two screw terminals are labelled on the top side, on the
side away from the wire entry: `+ SPK -` at J2 and `+ 36V -` at J3, with +
over pin 1 (the speaker's hot side, and +36 V). Key `terminals` in
`layout.py`. The bottom silkscreen already names each pin.

Revisions are letters: REV A is the first board sent for fabrication, and
the letter goes up whenever the copper, holes or outline change. `REV` is in
`pcbgen.py` and `build.py` (schematic title block).

`pcbgen.tidy_silk()` then places every top-side reference and test point
name level, at one size, beside its part and clear of pads, other parts,
other text and the board edge. Three references stay where they were (Q7,
Q10, Q11, under the heatsinks). `route.py <board> silk` reruns only this
step on a routed board.

### Bench test stand

`test_stand.svg` (from `kicad/gen/teststand.py`): a free-standing cradle
in 3 mm sheet, made of two identical feet, a sill and a cross rail. Nothing
has to be screwed; the panel is lifted in and out.

- Each foot has a 3.25 mm groove that the panel drops into, between a
  finger in front of the panel (40 mm up from its bottom edge) and a
  full-height post behind it. The foot reaches 45 mm in front of the panel
  and 150 mm behind it.
- The sill stands on edge in the bottom of both grooves, half-lapped into
  the feet. The panel's bottom edge rests on it along its whole length,
  20 mm above the bench. An ear at each end of the sill, 0.4 mm clear of
  the panel's end, stops the panel sliding sideways.
- The cross rail drops into half-depth slots at the back of the feet,
  130 mm behind the panel. Sill and rail hold the feet square and 310 mm
  apart.
- Optional, for longer use: an M4 x 12 screw through each upper corner
  hole of the panel into a captive nut in the post. The finger covers the
  lower corner holes.
- The feet are outside the boards and low at the back, so both board
  faces, the sides and the back edge stay open. Nothing on the panel
  changes.

Not built; the groove and lap fits need the same test cut as the ribs.
Renders from `kicad/gen/assembly.py`:
`kicad/render/test_stand_3d.png` (feet alone),
`test_stand_panel_rear.png` and `test_stand_panel_front.png` (holding
the panel).

Both boards rerouted with no connection missing: power amp 1712 mm on the
bottom, 414 mm on top, 33 vias (27 nets); preamp 1488 mm, 160 mm, 15 vias
(38 nets), with the added inserts. The design
rule check shows no clearance, short, hole or unconnected errors.

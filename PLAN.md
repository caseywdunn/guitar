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
- Supply: 24 V regulated is recommended for the preamp board (see
  Review notes); 12 V works but leaves every stage with only about
  ±4 V of swing, so the clean stages clip at nearly the same drive as
  the stage meant to clip. A series resistor and local cap can drop
  stage 2 alone to ~12 V if a squashier feel is wanted.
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
2.2 k at Id ≈ 0.25 mA. Solving gain = gm·Rd/(1 + gm·Rs) gives
gm ≈ 0.62 mS for this J201 at this current. The stage gains below use
that figure; a different J201 will land within roughly ±50 % of it,
which is why drains need trimming.

### Stage 1 (input, clean)

- J201, gate to ground through 1 M (sets the 1 M input impedance),
  47 k–100 k series gate-stop resistor at the jack for RF and stability.
- Rs 2.2 k, unbypassed. Rd 15 k. Gain ≈ 0.62·15/(1 + 0.62·2.2) ≈ 4x.
- Bias target: drain at 55–60 % of the rail.
- Unbypassed source keeps this stage linear and makes its gain
  insensitive to the JFET's gm. It clips at about 1 V peak input on
  a 12 V rail (≈2 V peak on 24 V). On 12 V a hard humbucker hit gets
  a touch of first-stage softening; only on 24 V is it truly clean.
- Output coupling cap 0.022 µF into the 500 k gain pot (−3 dB at
  14 Hz). Reduce to 4.7–10 nF (68–32 Hz) if the overdrive is muddy;
  this is the first bass-shaping point.

### Stage 2 (overdrive)

- J201, gate fed from the gain pot wiper through a 47 k gate-stop.
  The pot provides the DC gate return.
- Rs 2.2 k with a partial-bypass capacitor Cs. Rd 22 k.
  High-frequency gain ≈ gm·Rd ≈ 13x; below the bypass corner the
  gain falls to ≈ 5.8x, a 7.5 dB bass shelf before the clipping
  point. With Cs = 1 µF the shelf is between about 70 Hz and 170 Hz;
  0.47 µF moves it to 150–370 Hz (tighter), 4.7 µF to 15–37 Hz
  (fuller). This is the second bass-shaping point.
- Bias: drain at about 55 % of the rail for symmetric clipping.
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
| Treble pot | 250 k audio |
| Bass pot | 250 k audio |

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
- Bias divider 100 k / 100 k from the preamp rail; divider midpoint
  to the base through 220 k; bootstrap cap 10 µF from the emitter
  back to the divider midpoint.
- Emitter resistor 10 k to ground (Ie ≈ 0.5 mA on 12 V, ≈1 mA on
  24 V).
- Input impedance: the bootstrap multiplies the 220 k by roughly 20,
  and β·10 k is about 2 M, so Zin is well over 1 M. Input from the
  tone stack through 0.022 µF.

Q4, common-emitter (gain):
- From Q3's emitter through 1 µF to Q4's base.
- Base divider 100 k / 15 k (on 12 V; 220 k / 15 k on 24 V) for a
  base at about 1.6 V.
- Emitter resistor 2.2 k total: 1.5 k unbypassed, 680 ohm bypassed
  by 22 µF. Collector resistor 10 k. Ic ≈ 0.45 mA, collector at
  about 7.5 V (12 V rail) or 19 V (24 V rail).
- Gain ≈ 10 k / (1.5 k + re) ≈ 6.5x (16 dB). Moving the split of
  the 2.2 k changes the gain over roughly 4x (none bypassed) to 10x
  (1 k unbypassed) without changing bias. Start at 4–5x; see the gain
  structure below.
- Output impedance ≈ 10 k, which is fine for a 100 k master pot.
- This stage clips harder and more symmetrically than the JFETs. If
  it is to stay clean it must have headroom over stage 2's clipped
  output, which is the main argument for the 24 V preamp rail. On
  12 V it becomes a second clipping point at nearly the same drive.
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

Levels for a 300 mV peak input (a normal single-coil chord; a hard
humbucker hit reaches about 1 V peak), with the gain pot passing 30 %
of the signal and the tone controls at midrange (about −14 dB):

| Node | Level (peak) | Comment |
|---|---|---|
| Guitar | 0.30 V | |
| Stage 1 out | 1.2 V | 4x, clean |
| Stage 2 in | 0.36 V | gain pot at 30 % |
| Stage 2 out | 4.7 V | 13x: at the onset of clipping |
| Tone stack out | 0.9 V | −14 dB |
| Recovery out | 4.2 V | 4.5x |
| Master | 0.7 V needed for 15 W | master at about 17 % |

Reading the table: with the gain pot at 10 % the amplifier is clean
all the way through; at 30 % stage 2 starts to round the peaks; at
full it is driven 3x past clipping. The recovery stage at 4.5x
reaches 4.2 V peak at the same setting, so on a 12 V rail (±4.5 V
swing) it clips at the same moment stage 2 does, which is why the
24 V rail is recommended for the preamp board. There is about 12 dB
of spare gain in the chain; the master runs low and hot pickups are
handled by backing off the gain pot.

## Power Amplifier

Use a traditional single-supply, capacitor-coupled Class AB topology
with complementary silicon bipolar output transistors.

Candidate components:

- Small-signal transistors: 2N3904, 2N3906.
- Driver transistors: BD139, BD140.
- Output transistors: TIP41C, TIP42C.
- Alternative period-style output transistors: 2N3055, MJ2955.
- Thermal bias compensation: heatsink-coupled Vbe multiplier.
- Output emitter resistors: approximately 0.22–0.47 ohms.
- Output coupling capacitor: approximately 2200–4700 uF.

Electrical targets for 15 W into 8 ohms:

- Output voltage: 10.95 V RMS.
- Peak output voltage: 15.49 V.
- Peak-to-peak output voltage: 30.98 V.
- Peak output current: 1.94 A.
- Nominal supply: 36 V DC, subject to headroom requirements.

Include appropriate bias stabilization, frequency compensation,
negative feedback, heatsinking, safe operating area margins,
short-circuit protection, and reactive-load stability.

Investigate adjustable mixed voltage/current feedback to increase
effective output impedance and reproduce some of the speaker
interaction characteristic of tube amplifiers. With a
capacitor-coupled output the current-sense resistor (0.22–0.47 ohm)
goes in the speaker return to ground, and a pot mixes its voltage
into the feedback node.

## Power Supply

Use an external regulated AC/DC adapter to avoid mains wiring
inside the amplifier.

Candidate supply:

- Cincon TRH70A360-01E03 VI.
- 36 V DC, 2 A, 72 W.
- Center-positive 5.5 x 2.1 mm barrel connector.

Internal power distribution:

- 36 V rail for the power amplifier.
- Filtered, linearly regulated 24 V (or 12 V) rail for the
  preamplifier: series resistor, Zener, and an emitter follower
  pass transistor, with an RC after it. The preamp draws under
  10 mA, so a discrete regulator is trivial.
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

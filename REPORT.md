# Tillman FET Preamp Test Report

15 December 2026 · Casey Dunn

Live version with interactive charts: https://claude.ai/artifact/37MyFgXp9zAifuBrSnCozj

The preamp works as designed once a gate and source swap on the J201 was corrected: 5.0 dB inverting gain, flat across the audio band, 6.0 kΩ output impedance, and noise below the scope's floor on battery power. The one caveat is the bench supply, whose ripple passes almost straight through to the output.

## Summary

Every parameter lands on or near the published design. Drain bias runs slightly lean, which costs a little positive-side headroom and nothing else.

| Parameter | Measured | Design |
| --- | --- | --- |
| Drain bias (V) | 7.32 | 5 to 7 |
| Gain at 1 kHz | 5.0 dB (1.78x), inverting | 3 dB |
| Response | flat 20 Hz to 5 kHz, -1 dB at 20 kHz, -3 dB near 40 kHz | flat |
| THD at 200 mVpp in | 1.3%, second harmonic | graceful overload |
| Output at 2.5 Vpp in | 3.75 Vpp, 20% THD | about 3.5 Vpp |
| Output impedance | 5.97 kΩ | 6 kΩ |
| Output noise, battery, input shorted | under 135 µV RMS, scope floor | low |
| Supply current | about 0.25 mA | about 0.5 mA |

Circuit: [A Discrete FET Guitar Preamp](https://till.com/articles/GuitarPreamp/index.html), J. Donald Tillman. J201 common-source stage, R1 3.0 MΩ, R2 2.2 kΩ, R3 6.8 kΩ, R4 51 kΩ, C1 4.7 µF, C2 10 µF, 9 V supply. Built Manhattan style on a 3 by 4 inch copper-clad board.

## Intended use

This is a buffer that sits at the guitar and goes before the cable into a regular amp or pedals. It is not a preamp for driving a power amp.

Tillman's stated goals make the role clear. Gain is held to 3 dB because the pickup already produces enough voltage; what it lacks is the ability to drive a long cable and low-impedance inputs. A pickup is a few kΩ in series with several henries, so cable capacitance forms a lowpass that dulls the highs, and the volume pot adds treble loss when turned down. A 3 MΩ input and a 6 kΩ output between the pickup and the cable removes both effects. He suggests mounting it on the guitar, on a strap, or in the plug end of the cable.

The measurements fit that purpose:

- 6 kΩ output impedance is fine into a 1 MΩ amp input or a pedal, and loses only 4 dB into a 10 kΩ pedal. A power amp expects a source well under 1 kΩ.
- 5 dB of gain turns a 100 mV to 1 V guitar signal into 200 mV to 1.8 V, which is still instrument level. A power amp needs line-level drive and a volume control ahead of it, and this provides neither.
- About 1 Vpp of clean input with soft compression above it is tuned to pickup levels, not to a mixer or power amp.

To drive a power amp directly it would need a second stage with real gain and a low output impedance, plus a volume control. As built, it belongs between the guitar and the cable, on a battery, feeding a normal amp.

## Test setup

All measurements were driven over the LAN by SCPI scripts, with the instruments on the bench and the preamp wired as below.

| Item | Detail |
| --- | --- |
| Signal source | Siglent SDG1032X, channel 1, sine, HiZ load setting, 0 V offset, direct into the preamp input |
| Scope | Siglent SDS1202X-E, 20 MHz bandwidth limit on both channels |
| Channel 1 | 10X probe on the preamp input at the jack tip, ground clip on the copper plane |
| Channel 2 | Direct 1 MΩ BNC input through a guitar cable and 1/4 inch to BNC adapter; this is the load |
| Extra load | 10 kΩ across a BNC T for the output impedance test only |
| Power | Bench supply at 9 V with a 10 mA current limit, later a 9 V battery for the noise tests |
| Levels | 200 mVpp for gain and sweep, 100 mVpp to 4 Vpp for headroom, 2 mVpp or shorted input for noise |

Gain and phase at each frequency come from a least-squares sine fit to both channels, not from the scope's own cursors. THD comes from fitting the first ten harmonics to the output record.

## Bias and the J201 pin swap

The first power-up showed the drain at the 9 V rail and the input node sitting at 0.84 V, which is the signature of a gate and source swap. With the true source on the 3 MΩ input resistor the FET self-biases to a fraction of a microamp, the source settles near pinch-off and the drain never moves off the rail.

| Node | Before fix (V) | After fix (V) |
| --- | --- | --- |
| +9 V rail | 8.99 | 8.99 |
| Drain, R3 to C1 junction | 8.99 | 7.32 |
| Input node, gate | 0.84 | 0.00 |

After the swap was corrected the drain sits at 7.32 V, which is 0.25 mA through R3. Tillman's window is 5 to 7 V and his design current is 0.5 mA, so this particular J201 runs lean. It still works; the effect is slightly less gain than a centered device and about 1.7 V of headroom toward the rail before the positive output swing starts to compress.

## Frequency response

![Gain vs frequency](plots/tillman/frequency_response.png)

The rolloff above 10 kHz is the 6 kΩ output impedance driving the cable and scope capacitance. The corner near 40 kHz implies about 650 pF on the output, which is a normal guitar cable plus adapter. Phase is 180 degrees through the midband and lags a further 27 degrees by 20 kHz, consistent with that single pole.

## Headroom and distortion

![Output level and THD vs input level](plots/tillman/headroom.png)

At 200 mVpp in, the second harmonic is 39 dB below the fundamental and the third is 71 dB down. At 2 Vpp in they are 17 dB and 27 dB down. There is no hard clipping anywhere in the range: the positive output swing compresses softly from about 1.4 V upward as the drain approaches the rail, while the negative swing runs past 3 V. That asymmetry is the lean bias, and a centered device would push the onset of compression higher.

## Output impedance

Output impedance is 5.97 kΩ, measured at 1 kHz with 500 mVpp in. Open circuit into the 1 MΩ scope input the output was 871 mVpp; with 10 kΩ across the BNC T it fell to 543 mVpp, a ratio of 0.624. That is the expected divider for 6 kΩ driving 10 kΩ. A pedal with a 10 kΩ input would therefore take 4 dB off the level, while a 1 MΩ amp input loses nothing.

## Noise and power supply

![Bench supply rail ripple](plots/tillman/rail.png)

![Output noise, battery, input shorted](plots/tillman/noise_short.png)

The preamp's own noise is below what the scope can resolve. The bench supply, not the circuit, set the noise floor in the first measurement.

| Condition | Output noise, 20 Hz to 20 kHz (µV RMS) |
| --- | --- |
| Bench supply, input terminated by generator | 3600 |
| 9 V battery, input terminated by generator | 122 |
| 9 V battery, input shorted to ground | 135 |
| Scope floor, 2 mV/div, 8-bit | about 100 |

The bench supply carried 5 mV RMS of ripple, 50 mVpp, with a broad hump between 100 and 400 Hz and switching products at 27.85, 40 and 50 kHz. The same spectrum appeared at the output at about 70% amplitude. A common-source stage has almost no supply rejection: rail ripple reaches the drain through R3 with only the drain-load divider to attenuate it.

On battery the audio-band output noise fell to 135 µV RMS with the input shorted, which is within a factor of two of the scope's quantization floor at that sensitivity. Input-referred, that bounds the preamp below 75 µV RMS, or better than 60 dB under a 100 mV guitar signal. A J201 stage is expected to sit a few microvolts, well below this bound.

A 27.85 kHz spur of 0.3 to 1.7 mV remained in every battery measurement, including on a shorted node. It is environmental or scope-borne pickup, larger when the generator cable is connected, and lies outside the audio band.

## Recommendations

Nothing needs fixing. Two optional changes would improve it.

1. Centre the bias. Change R2 from 2.2 kΩ to about 1.5 kΩ and re-check the drain for close to 6 V. This raises drain current toward 0.5 mA, moves the onset of positive-side compression higher and lowers distortion at a given level. Alternatively try a few J201s and keep one that lands in the 5 to 7 V window with the stock R2.
2. Power it from a battery, or filter the supply. If a bench or wall supply must be used, add 1 kΩ in series with the +9 V feed and 100 µF from the preamp side to ground. That corners at 1.6 Hz and drops the rail by about 0.25 V at this current, which is harmless.

The large copper ground plane is fine and helps. The only layout-sensitive node is the gate, which sits at 3 MΩ: keep its pad small and the wiring from the input jack and R1 short.

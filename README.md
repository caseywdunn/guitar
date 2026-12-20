# guitar

A guitar amplifier build around a Celestion Eight 15 speaker (8 inch, 15 W). This repo
collects the pieces as they come together: the cabinet cut file, a Tillman FET preamp
build and its test report, and the bench tooling used to measure things over the LAN.

## Contents

- `PLAN.md` — design plan for the full amplifier, with review notes.
- `REPORT.md` — test report for a build of the
  [Tillman discrete FET guitar preamp](https://till.com/articles/GuitarPreamp/index.html)
  (J201 common-source buffer, 9 V). Measured 15 December 2026.
- `tools/` — Python harness that drives the bench instruments over raw SCPI (TCP port 5025).
  - `sds.py` — minimal socket client with `write`, `query`, and binary-block `query_raw`.
  - `preamp_test.py` — `Rig` class wrapping the generator and scope, plus the test commands.
  - `scan.py` — sweeps the subnet for anything answering `*IDN?` on port 5025.
- `data/` — raw results as JSON (`sweep.json`, `headroom.json`, `zout_open.json`).
- `plots/` — figures referenced by the report.
- `cabinet.svg` — cut file for a speaker cabinet: finger-jointed baffle, back frame, sides, top,
  bottom and amp panel laid out on a 1219.2 by 609.6 mm (4 by 2 ft) sheet, with an
  8 inch speaker cutout and mounting holes. Red strokes are cuts, blue text is labels.

## Instruments

| Instrument | Address |
| --- | --- |
| Siglent SDS1202X-E oscilloscope | 192.168.68.92 |
| Siglent SDG1032X function generator | 192.168.68.87 |

Both drop SCPI commands sent back to back; the harness paces writes by about 150 ms
and verifies the generator output state after setting it.

## Running the tests

Needs Python 3 with numpy and matplotlib (the `sk` conda environment works).

```
cd tools
python preamp_test.py setup      # configure both instruments, generator output off
python preamp_test.py bias       # read DC level on scope channel 1
python preamp_test.py gain 0.2   # gain and phase at 1 kHz, 200 mVpp in
python preamp_test.py sweep 0.2  # 20 Hz to 50 kHz, writes sweep.json
python preamp_test.py headroom   # 100 mVpp to 4 Vpp with THD, writes headroom.json
python preamp_test.py thd        # harmonic breakdown at three levels
python preamp_test.py noise      # output noise with input terminated by the generator
python preamp_test.py zout 10000 # output impedance; prompts to attach the load
python preamp_test.py off        # generator output off
```

Wiring for the preamp tests: generator channel 1 into the preamp input, scope channel 1
with a 10X probe on the input, scope channel 2 direct on the output through a guitar cable.

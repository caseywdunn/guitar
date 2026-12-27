# guitar

A guitar amplifier build around a Celestion Eight 15 speaker (8 inch, 15 W). This repo
collects the pieces as they come together: the cabinet cut file, a Tillman FET preamp
build and its test report, and the bench tooling used to measure things over the LAN.

**[Try the amp simulator in your browser](https://dunnlab.org/guitar/docs/simulator.html)**:
it models the circuit stage by stage, plays riffs and steady notes through it and a speaker
model, and shows the waveform at nine points. Turn the knobs and listen.

## Start here

The amplifier is designed and simulated; it has not been built yet.

- **[docs/design.md](docs/design.md)** — the sound it is meant to make, how the circuit works
  stage by stage, and the reasons for each design decision.
- **[docs/results.md](docs/results.md)** — simulation results set against each design goal,
  with figures, and what simulation does not show.
- **[docs/preferences.md](docs/preferences.md)** — the design preferences the boards follow:
  two typefaces, references outside and values inside, blocks, arrows, bench features.
- **[PLAN.md](PLAN.md)** — working notes: component values, review notes and history.
- **[builds/](builds/README.md)** — bench records, one file per built device (breadboards and
  serial-numbered boards).
- **[REPORT.md](REPORT.md)** — bench test report for the earlier Tillman FET preamp build.

### Schematics and parts

| | Preamp | Power amp |
|---|---|---|
| Schematic (PDF) | [preamp.pdf](kicad/preamp.pdf) | [poweramp.pdf](kicad/poweramp.pdf) |
| Schematic (image) | [preamp_schematic.png](kicad/preamp_schematic.png) | [poweramp_schematic.png](kicad/poweramp_schematic.png) |
| KiCad project | [preamp.kicad_pro](kicad/preamp.kicad_pro) | [poweramp.kicad_pro](kicad/poweramp.kicad_pro) |
| Board render | [preamp_3d.png](kicad/render/preamp_3d.png) | [poweramp_3d.png](kicad/render/poweramp_3d.png) |
| Routed board | [top](kicad/render/preamp_top.png), [bottom](kicad/render/preamp_bottom.png), [fab files](kicad/fab/preamp.zip) | [top](kicad/render/poweramp_top.png), [bottom](kicad/render/poweramp_bottom.png), [fab files](kicad/fab/poweramp.zip) |
| Top legend | [as seen](kicad/legend/preamp_top_legend.pdf), [mirrored](kicad/legend/preamp_top_legend_mirrored.pdf) | [as seen](kicad/legend/poweramp_top_legend.pdf), [mirrored](kicad/legend/poweramp_top_legend_mirrored.pdf) |
| Netlist | [preamp.cir](sim/preamp/preamp.cir) | [poweramp.cir](sim/poweramp/poweramp.cir), [with sag](sim/poweramp/poweramp_sag.cir) |

Bill of materials for both boards: [kicad/bom.csv](kicad/bom.csv).
Parts that are not in the schematics (heatsinks, knobs, insulators, screws, jumper shunts) are kept by hand in
[kicad/extras.csv](kicad/extras.csv) and merged into it; prices and order quantities are in
[kicad/sourcing.csv](kicad/sourcing.csv).

### Mechanical

- Assembled panel renders: [from outside](kicad/render/assembly_front.png),
  [from inside](kicad/render/assembly_rear.png).
- [Wiring diagram](docs/wiring.svg): guitar, boards, panel parts, supply, attenuator and speaker.
- Whole cabinet: [rear left](kicad/render/cabinet_rear.png),
  [rear right](kicad/render/cabinet_rear_right.png),
  [rear, straight on](kicad/render/cabinet_rear_straight.png),
  [front](kicad/render/cabinet_front.png).
- Exploded: [from behind](kicad/render/cabinet_exploded.png),
  [from the front](kicad/render/cabinet_exploded_front.png).
- Amp panel: [cut file](amp_panel.svg), [preview](kicad/render/amp_panel.png).
- Board supports: [cut file](brackets.svg), [preview](kicad/render/brackets.png). Four laser-cut ribs that hold the boards to the panel.
- [Amp simulator](docs/simulator.html) ([live](https://dunnlab.org/guitar/docs/simulator.html)): a web page that models the circuit stage by stage, plays riffs and steady notes through it and a speaker model, and shows the waveform at nine points. Runs from the link, or open the file in a browser.
- Bench test stand: [cut file](test_stand.svg), [preview](kicad/render/test_stand.png). A free-standing cradle that the panel drops into, with optional screws at the upper corners. Renders: [stand alone](kicad/render/test_stand_3d.png), [with the panel, from behind](kicad/render/test_stand_panel_rear.png), [from the front](kicad/render/test_stand_panel_front.png).
- Speaker attenuator: [drawing](attenuator.svg), [preview](kicad/render/attenuator.png),
  [netlist](sim/attenuator/attenuator.cir).
- Cabinet: [cut file](cabinet.svg).

![Cabinet from behind, with the amp panel and the attenuator switches](kicad/render/cabinet_rear.png)

![Exploded view: amp panel, back frame, shell, speaker and baffle](kicad/render/cabinet_exploded.png)

![Assembled amp panel, seen from inside the cabinet](kicad/render/assembly_rear.png)

The cabinet renders are block models for checking fit and appearance
(`/usr/bin/python3 kicad/gen/cabinet.py`). The speaker is a generic 8 inch shape and the
finger joints are not drawn.

### Simulation results

All figures are simulated, not measured. They are regenerated by
`conda run -n spice python tools/sim_figures.py`, which also writes the numbers to
`data/<board>/sim_summary.json`.

| Figure | Shows |
|---|---|
| [Tone control range](plots/preamp/tone_controls.png) | Preamp response at the extremes of bass and treble |
| [Stage 2 bass shelf](plots/preamp/stage2_bass_shelf.png) | Less gain in the bass ahead of the clipping point |
| [Overdrive waveforms](plots/preamp/overdrive_waveforms.png) | The overdrive stage at three gain settings |
| [Harmonics against gain](plots/preamp/harmonics_vs_gain.png) | Which harmonics appear as the gain is turned up |
| [Touch response](plots/preamp/touch_response.png) | Compression with picking strength |
| [Distortion against power](plots/poweramp/thd_vs_power.png) | Power amp clean to 15 W |
| [Clipping](plots/poweramp/clipping.png) | Power amp driven past its limit |
| [Response and damping](plots/poweramp/response_and_damping.png) | Speaker load, with and without current feedback |
| [Sag](plots/poweramp/sag.png) | Supply and output during a loud burst |
| [Attenuation](plots/attenuator/attenuation.png) | Speaker attenuator at its two settings |

Numbers: [preamp](data/preamp/sim_summary.json), [power amp](data/poweramp/sim_summary.json),
[attenuator](data/attenuator/sim_summary.json).

## Contents

- `docs/` — design description (`design.md`) and simulation results (`results.md`).
- `PLAN.md` — design plan for the full amplifier, with review notes.
- `REPORT.md` — test report for a build of the
  [Tillman discrete FET guitar preamp](https://till.com/articles/GuitarPreamp/index.html)
  (J201 common-source buffer, 9 V). Measured 15 December 2026.
- `tools/` — Python harness that drives the bench instruments over raw SCPI (TCP port 5025).
  - `sim_figures.py` — runs the amplifier simulations and writes the figures and summary
    numbers used in `docs/` (needs the `spice` conda environment, not the instruments).
  - `sds.py` — minimal socket client with `write`, `query`, and binary-block `query_raw`.
  - `preamp_test.py` — `Rig` class wrapping the generator and scope, plus the test commands.
  - `scan.py` — sweeps the subnet for anything answering `*IDN?` on port 5025.
- `data/<board>/` — raw results as JSON. `data/tillman/` holds the Tillman preamp
  measurements (`sweep.json`, `headroom.json`, `zout_open.json`); `data/preamp/` and
  `data/poweramp/` are for the amplifier boards.
- `plots/<board>/` — figures, in the same per-board folders. `plots/tillman/` holds the
  measured figures referenced by the report; the others hold simulated figures.
- `sim/<board>/` — ngspice netlists per board (`tillman`, `preamp`, `poweramp`, `attenuator`), with shared
  device and source models in `sim/models.lib` and `sim/sources.lib`. Run from the board's
  folder, for example `cd sim/preamp && conda run -n spice ngspice -b preamp.cir`.
- `kicad/` — KiCad 10 projects, one per board (`preamp`, `poweramp`): schematics, PDFs,
  routed board files with test points, and `bom.csv`. Everything is generated by the scripts
  in `kicad/gen/`: `build.py` (schematics), `check.py` (compares connections with the
  netlists in `sim/`), `pcbgen.py` (board placement; run with `/usr/bin/python3`, which
  has KiCad's `pcbnew` module), `route.py` (places and routes a board and writes its fabrication files to `kicad/fab/`),
  `bom.py` (BOM and PDFs), `panel.py` (panel cut file), `brackets.py` (board support cut file), `teststand.py` (test stand cut file), `wiring.py` (wiring diagram),
  `assembly.py` and `cabinet.py` (renders).
  Regenerating overwrites edits made in the KiCad GUI.
  `kicad/legend/` holds a top-side legend for each board at full size, as seen and
  mirrored; the mirrored one is for ironing toner onto the bare top copper.
  These date from the home-etching plan; the boards will now be ordered with silkscreen
  (see "Ordered boards" in `PLAN.md`).
- `amp_panel.svg` — cut file for the rear amp panel in 3 mm stock, replacing the amp panel
  in `cabinet.svg`: holes for the pots, jacks, switches, fuse holder and earth stud.
  Red strokes are cuts; blue is legend and reference outlines, not cut.
- `attenuator.svg` — drawing of the speaker attenuator (plate, hole positions on the
  cabinet's back frame, wiring), from `kicad/gen/attenuator.py`. Not a cut file.
- `cabinet.svg` — cut file for a speaker cabinet: finger-jointed baffle, back frame, sides, top,
  bottom and amp panel laid out on a 1219.2 by 609.6 mm (4 by 2 ft) sheet, with an
  8 inch speaker cutout and mounting holes. Red strokes are cuts, blue text is labels.

## Instruments

| Instrument | Connection |
| --- | --- |
| Siglent SDS1202X-E oscilloscope | LAN, raw SCPI on port 5025 |
| Siglent SDG1032X function generator | LAN, raw SCPI on port 5025 |

Both take their addresses by DHCP, so the addresses move; `tools/instruments.py` finds them
on the local network by their identification strings and caches the result.

Both drop SCPI commands sent back to back; the harness paces writes by about 150 ms
and verifies the generator output state after setting it.

## Running the tests

Needs Python 3 with numpy and matplotlib (the `sk` conda environment works).

```
cd tools
python preamp_test.py setup      # configure both instruments, generator output off
python preamp_test.py bias       # read DC level on scope channel 1
python preamp_test.py gain 0.2   # gain and phase at 1 kHz, 200 mVpp in
python preamp_test.py sweep 0.2  # 20 Hz to 50 kHz, writes sweep.json to the current folder
python preamp_test.py headroom   # 100 mVpp to 4 Vpp with THD, writes headroom.json
python preamp_test.py thd        # harmonic breakdown at three levels
python preamp_test.py noise      # output noise with input terminated by the generator
python preamp_test.py zout 10000 # output impedance; prompts to attach the load
python preamp_test.py off        # generator output off
```

Wiring for the preamp tests: generator channel 1 into the preamp input, scope channel 1
with a 10X probe on the input, scope channel 2 direct on the output through a guitar cable.

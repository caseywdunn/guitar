# Discrete 15 Rev A fabrication review

26 December 2026 · commit `7eeeb66` · two assembled amps · standard two-layer OSH Park service

**Hold both orders as packaged.** The Gerbers look manufacturable. The power circuit has a device-rating violation in the connected simulation. The panel and mounting hardware have unresolved fit issues. The Mouser list covers the numbered BOM lines but omits the actual fuse and other build materials.

| Release | Decision | What would clear it |
|---|---|---|
| Power amp PCB | Hold | Protect Q5, settle power-entry protection and load limits, close transistor fit and insulation tolerances, then regenerate and recheck. |
| Preamp PCB | Conditional for a prototype | Resolve the pot and jack mounting stack with the panel. Derate or redesign J10. Check the test-point drills and sockets before committing. No signal-path pin swap found. |
| Mouser | Hold the full CSV | Resolve J7 and F1, protection components, heatsink fasteners and sockets. Account for the separate materials below. |
| Panel and ribs | Hold | Add relief for the pots, check usable threads and clearances, update J7 to the chosen jack and test-cut the slots. |

## 1. Electrical findings that affect release

### Q5 exceeds its reverse base-emitter rating

Q5 is the 2N3906BU at the power input, named Q1 in [poweramp.cir](../sim/poweramp/poweramp.cir). Its base can keep rising after the output runs out of positive swing. [onsemi specifies a 5 V emitter-base limit](https://www.onsemi.com/pdf/datasheet/pzt3906-d.pdf) for this PNP. The two standalone decks hide this interaction because one terminates the preamp in 56 kΩ and the other drives the power stage with a small ideal source.

Run `conda run -n spice python tools/check_overdrive.py` from the repository root. The [test](../tools/check_overdrive.py) joins the actual simulation decks at the master wiper, removes the 56 kΩ test load and the independent power amp signal source, includes R20/C16 after an ideal 12 V regulator, and uses the stock transistor models. These are **simulation results**, with the stiff 36 V rail, gain and master full, bass and treble at half electrical resistance, and a 1 kHz sine ahead of the modeled pickup. The measurement window is 100–120 ms.

| Source peak | Load | Q5 peak base minus emitter | Mean load power |
|---|---|---:|---:|
| 50 mV | 8 Ω | 1.73 V | 27.60 W |
| 300 mV | 8 Ω | **7.56 V** | 20.05 W |
| 300 mV | Speaker model | **7.55 V** | — |
| 300 mV | 8 Ω with trial Q5 clamp | 0.61 V | 32.00 W |

The model omits reverse breakdown. Above 5 V the result indicates stress, and the precise voltage and power are unreliable. A separate run through 1.2 s still demanded about 8 V at 1 kHz. The [breadboard](../builds/preamp-bb1.md) also produced multi-volt swings, though its actual devices and load differ.

- Add a reverse B-E clamp footprint close to Q5. The trial small-signal silicon diode has its **anode at Q5 base, pad 2, and cathode at emitter, pad 1**. Check available drive current and series resistance at R40, distortion, recovery and stability with a real diode model and hardware. This is a candidate change. The trial is only in the test script.
- Define the maximum drive into the speaker. The clamp still permits excessive sustained output. The project identifies the existing driver as 15 W. The [current Eight 15 listing](https://celestion.com/product/eight-15/) says 20 W, so use the label on the owned driver. The resistor figures indicate available drive. Actual speaker dissipation depends on impedance and programme material. Use a limiter, a suitably rated load or verified attenuation for sustained clipping. The master knob alone provides no hard ceiling.
- No short-circuit limiter protects the output transistors. C26 stores about 3.05 J at 36 V. Keep the wiring insulated and consider output protection before release, especially if the speaker path is externally accessible. The adapter limit and input fuse cannot protect against every output fault.

### J7, F1 and reverse polarity

- **J7** is listed as 48 V in [the generator](../kicad/gen/build.py) and [DigiKey](https://www.digikey.com/en/products/detail/switchcraft-inc/712A/109407). [Switchcraft's own 712A page](https://www.switchcraft.com/dc-power-jack-0-100-2-5mm-pin-solder-lugs-termination/712a/) lists 24 V, 5 A. Require manufacturer confirmation for 36 V or change it. [Tensility 54-00402](https://www.tensility.com/products/54-00402) is a 48 V, 11.5 A, 5.5 × 2.5 mm candidate sold by [DigiKey](https://www.digikey.com/en/products/detail/tensility/54-00402/27685452). It needs a new panel cutout and a check against C26 and H1. Confirm mating depth and center polarity.
- **F1** buys only [Schurter 0031.1081](https://www.schurter.com/en/datasheet/typ_fef.pdf). There is no cartridge in the order. The named [Littelfuse 218](https://www.littelfuse.com/assetdocs/fuse-218-datasheet?assetguid=A96D72B7-5296-4815-88B4-98B2F6738874) lists AC interruption. Select an explicitly DC-rated fuse for the actual source, fault current and inrush. If retaining T3.15 A, [Schurter 0001.2509](https://www.schurter.com/en/datasheet/typ_spt_5x20.pdf) is a 5 × 20 mm option with a published DC rating, Mouser `693-0001.2509`, at least two plus spares. Confirm the holder's DC suitability too.
- **D1** is correctly oriented as a shunt, cathode to +36 V. The assertion in [wiring.svg](wiring.svg) that it will blow F1 is unsafe to rely on. A 4 A current limit would be just 127% of 3.15 A. The 218 is specified to hold at 150% for at least an hour. The [1N5404G](https://www.onsemi.com/pdf/datasheet/1n5400-d.pdf) is rated 3 A average under specified conditions. A supply may also shut down and retry. Use a rated series reverse-blocking device or MOSFET circuit ahead of J3 or on the PCB. Verify startup, heat and voltage drop. Changing only the fuse part number does not address this.
- **JP2** bypasses R37, so the 4700 µF inrush passes through the [3 A header](https://www.we-online.com/components/products/datasheet/61304011121.pdf) and [shunt](https://www.we-online.com/components/products/datasheet/60900213421.pdf). Check actual switch-on current and adapter restart behavior. With sag enabled, an ideal 36 V step initially puts 130 W into R37 with a 47 ms RC time constant. Check pulse energy and repeat rate as well as steady dissipation. Move shunts only with power off and the supply discharged.
- The panel is acrylic. H1 connects to DC return and does not establish protective earth by itself. Verify the isolated adapter's earthing before attaching grounded instruments. Keep both speaker wires on J2, including the R38 return.

### Supply, bias, heat and stability

| Check | Result and consequence |
|---|---|
| Preamp operating point | Standalone ngspice gives 8.29 V and 6.56 V drains, 9.65 V at Q3 emitter and 14.64 V at Q4 collector. The breadboard's approximately 30 and 42 kΩ drain loads are inside the 10–60 kΩ range. [MMBFJ201 spread](https://www.onsemi.com/pdf/datasheet/mmbfj202-d.pdf) can still put parts outside trim range. Verify each drain. |
| J10 rating | A 20 mA add-on on +12 V alone drops **4.4 V** across R20 before the JFET load. That node would be about 7.5 V with a nominal regulator. At 35 mA total through R19, it dissipates 0.270 W against a 0.25 W rating. A conservative budget including both regulators' ground currents can reach that range. At 20 mA extra on U2, the [ST data](https://www.st.com/resource/en/datasheet/l78l.pdf) allow roughly 0.4 W and an 80 °C rise in TO-92. Remove the blanket 20 mA claim, or provide a separately budgeted supply. Verify minimum load and rail regulation. |
| Decoupling | The 10 µF C15 pad is about 22 mm from U2 output in a straight line, with a much longer trace. Add local input/output bypass footprints at U1/U2 and a high-frequency VCC bypass near the output stage. ST characterizes the regulators with 0.33 µF input and 0.1 µF output. Verify supply overshoot below U1's 40 V absolute maximum. |
| Power stage nominal | 18.49 V midpoint, 25.13 mA idle, gain 22.16 V/V. RV5 sweep at 36 V covered 16.87–19.81 V. A 0.70 V peak 1 kHz drive gave about 15.1 W into 8 Ω, a 1 V peak drive about 21.7 W. |
| RV6 and thermal tracking | R27 plus RV6 from 1120 to 620 Ω produced 0.58 to 358 mA in the nominal model. The wiper is tied to the safe end. With 770 Ω, changing Q7, drivers and outputs from 27 °C together to 40, 55 and 70 °C respectively raised idle current from 25 to 119 mA. The imposed temperatures illustrate sensitivity. This test cannot predict thermal runaway. Verify tracking during warm-up and after sustained drive. |
| Resistors and capacitors | In the trial clamp run R28 averaged 0.219 W over the 20 ms window against 0.25 W nominal. Check sustained drive and temperature derating. At 15.1 W, R31/R32 averaged about 0.32 W each. At 0.51 V peak drive, estimated output device dissipation was about 3.8 and 4.2 W. In the sag deck R37 averaged 4.37 W late in the 1 V peak burst. Stand [R37](https://www.te.com/en/product-1623795-2.html) off the board. Electrolytic DC polarities and 50 V ratings look appropriate for nominal operation. [C24](https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-uhw.pdf) has about 2.57 A ripple allowance at 120 Hz from the series table, versus 1.37 A RMS at 15 W into 8 Ω. |
| Loop and return paths | An AC voltage injection at the MID end of R33 indicated roughly 87° phase margin near 215 kHz at nominal bias into 8 Ω. With minimum bias and the generic speaker plus 1 nF, about 57°. This checks the main loop in generic models only. Q10 and Q11 base nets total about 138 and 79 mm respectively. C26 is distant, ground fills are interrupted, and the two interboard grounds form a loop. Shorten drive and supply loops where possible, reserve base stopper positions and verify local oscillation, hum and clipping recovery on the bench. |
| Power-on | In a screening run with a 45 ms linear supply ramp, 10 kΩ input termination and 8 Ω output, the speaker terminal reached about 12 V peak with sag bypassed and 8.7 V with sag. Actual results depend on the adapter and preamp. Test startup and shutdown into a dummy load and consider muting. |

## 2. Component fit and mechanical stack

### The control panel needs a fit test before the board positions are locked

[RV1–RV4](https://www.bourns.com/docs/Product-Datasheets/PTD90.pdf) have a **0.8 ± 0.2 mm forward projection** below the bushing, about 2 mm wide and 0.8 mm high, centered about 6 mm below the shaft. [The panel script](../kicad/gen/panel.py) cuts plain 7.2 mm holes with no relief for it. The 5 mm pin setback assumes a flush mounting face. The board is also constrained by J1 and two rear screws. A projecting tab against solid acrylic puts these dimensions in conflict.

- Allow for each tab with a relief in the panel or confirm a suitable tab removal method. Check the actual 15 mm K shaft parts. Their 5 mm threaded length leaves **2 mm** for the washer and nut through 3 mm acrylic, or roughly 1.2 mm if the tab holds the part away. Check full nut engagement and knob clearance. Consider a longer bushing or a local recess if necessary.
- The M7 bushing has 0.10 mm radial clearance in a perfect 7.2 mm hole against a specified axis height of 6.5 ± 0.3 mm. Check an acrylic coupon with J1, the pots, nuts and knobs on one board before soldering. Confirm the board can sit flat on its supports without loading the solder joints. Allow for tolerances in the cut.
- The 2.50 mm pad pitch agrees. The 1.00 mm holes are at Bourns' lower limit before fabrication tolerance. Consider 1.10 mm. The [Davies 1106WA](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6167/1106WA.pdf) spline and 18.5 mm knob diameter look compatible with the 6 mm, 18-tooth shafts and ≥30 mm spacing. The section shows about 16.8 mm depth from the skirt. Check grip and nut clearance with about 12 mm shaft exposed. The [assembly model](../kicad/gen/assembly.py) and footprint graphics approximate the longer 20/7 mm version.
- [Neutrik NMJ4HCD2](https://www.neutrik.com/en/product/nmj4hcd2) agrees with the board and panel at nominal dimensions. The tip pair is 16.7 mm behind the face, sleeve pair 4 mm, lateral span 16.23 mm, axis 7.53 mm above the board. The 11.4 mm hole is 1.03 mm above the knob line. The 3 mm panel is within the jack's thickness range. SN is intentionally unused. Check the empty jack grounds the input with J9 fitted and opens the short with a plug inserted.

### Output devices and heatsinks

The [Boyd 529802B02500G drawing](https://info.boydcorp.com/hubfs/Thermal/Air-Cooling/Boyd-Board-Level-Heatsinks-Catalog.pdf) supports the 41.91 × 25.4 × 38.1 mm envelope and 25.4 mm pin spacing. The 2.36 mm pins have 2.7 mm holes. Nominal gap between bodies is 6.59 mm. Check the actual corner clearance and wire access at J3. The 1.57 mm web has a 3.17 mm hole 18.29 mm up. Verify the fin opening, pin centering, tab height, lead reach and bend before soldering the sinks.

**Do a dry assembly with the exact hardware.** The [7721-7PPSG washer](https://www.digikey.com/en/products/detail/boyd-laconia-llc/7721-7PPSG/1625304) is sized for a #4 screw with a 2.95 mm bore. The BOM pairs it with an M3 × 12 screw. Fit is not guaranteed. Use a verified set of screw, washer and nut that fits both the transistor and the web. Check the shoulder diameter, insulating length, nut engagement and torque on both assemblies.

- Q10 (collector VCC) and Q7 (collector BIAS_T) mount on opposite faces of HS2 with a common screw. Q11 (collector ground) mounts on HS1. The three insulating pads are included. There are two shoulder washers for the TO-220s. Verify Q7's molded hole and hardware isolate its collector, especially with a conductive nut and screw.
- Before wiring and again after tightening, check each collector against the sink and screw, and check the shared assembly for a collector-to-collector short. Avoid burrs and torn pads. Verify thermal contact of Q7. Waive only the specific KiCad overlaps after this passes.

### Holes and sockets

[OSH Park's drill tolerance](https://docs.oshpark.com/submitting-orders/drill-specs/) is ±0.0635 mm. These diagonal checks use simultaneous maximum rectangular lead dimensions. Rounded corners and typical parts may fit. The current drawings do not guarantee that result.

| Parts | Lead section and diagonal | PCB hole | Action |
|---|---|---:|---|
| [Q6–Q8, onsemi BD139](https://www.onsemi.com/pdf/datasheet/bd139-d.pdf) | 0.85 × 0.60 mm, 1.04 mm | 1.00 mm | Check finished hole size with samples or enlarge. |
| [Q9, ST BD140](https://www.st.com/resource/en/datasheet/bd139.pdf) | 0.88 × 0.63 mm, 1.08 mm | 1.00 mm | Same. Check physical E-C-B order from the marked side when reading ST's package numbering. |
| [Q10/Q11, onsemi TIP41C/TIP42C](https://www.onsemi.com/pdf/datasheet/tip41a-d.pdf) | Narrow section 0.96 × 0.61 mm, 1.14 mm | 1.10 mm | Include lead forming and final mounting height. Physical order B-C-E. |
| [31 Keystone loops](https://www.keyelco.com/product-pdf.cfm?p=1309) | Recommended 1.02 mm hole | 1.00 mm | Trial the spring fit or use the maker's size. |
| [J2/J3, Phoenix 1715022](https://www.phoenixcontact.com/en-us/products/printed-circuit-board-terminal-mkds-15-2-1715022?type=pdf) | 0.9 mm square, 5 mm pitch | 1.30 mm | Matches the recommended hole and pitch. Confirm screwdriver and wire access. |

If increasing drills, maintain the annular ring and rerun clearance and routing checks. Avoid drilling out plated holes during assembly.

[Samtec SS-103-T-2](https://suddendocs.samtec.com/catalog_english/ss.pdf) has 0.51 mm round tails for the 0.8 mm holes. Removing the center pin leaves 5.08 mm across 5.00 mm pads. Its contact accepts 0.38–0.56 mm leads. C3's 0.50 ± 0.05 mm leads fit. [C5](https://product.tdk.com/en/search/capacitor/ceramic/lead-mlcc/info?part_no=FG28C0G1H471JNT06) and [C20](https://product.tdk.com/en/search/capacitor/ceramic/lead-mlcc/info?part_no=FG28C0G1H101JNT06) can reach 0.60 mm. **Solder C20 directly.** An intermittent compensation capacitor could destabilize the amplifier. Check actual lead sizes before socketing C5.

### Rear panel, case and supports

- **SW2 and C19 have very little margin.** With [Carling 110](https://www.carlingtech.com/sites/default/files/110-SeriesTog_Details_%26_COS.pdf) upright, the switch body is centered at power-board x = 98 mm and 28.5 mm above the board. Its lower edge is about 17.2 mm high. [C19](https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-uhe.pdf) can be 10.5 × 17.5 mm at x = 105.14, y = 19.59 mm. Projected depth clearance to the 14.22 mm switch body can be as little as 0.12 mm before the lugs and wires. This is a bounding-box warning. Raise the switch a few millimeters if feasible and route lugs clear.
- The planned J7 and C26 have about 0.45 mm lateral clearance at nominal diameters where their depths overlap. Check the new jack, H1, nuts, lugs, insulation and wire bends against the 18 mm can. C26 at up to about 41.5 mm high fits the nominal 52.5 mm above-board opening.
- From [layout.py](../kicad/gen/layout.py) and the cut files, the boards plus 10 mm gap use 285 mm of the 296 × 92 mm opening with 5 and 6 mm side margins. Facing signal and supply pad pairs align, about 17 mm across. The six 3.2 mm board holes agree with the four ribs. The six 4.3 mm panel holes match the frame grid at x = −155, 0, 155 mm and y = ±53 mm.
- The 3 mm tab slots have no nominal slack. Test one slot, rib and nut pocket with the intended stock and laser. The assumed kerf is 0.127 mm. The 183 mm baffle cutout and 195 mm bolt circle agree with the [Celestion drawing](https://celestion.com/product/eight-15/). Confirm the owned speaker, terminal orientation, magnet and lead clearance. The cabinet render uses a generic speaker. Use [the acrylic panel](../amp_panel.svg) in place of the spare wooden amp panel in [cabinet.svg](../cabinet.svg). [The optional attenuator drawing](../attenuator.svg) needs separate mounting and drilling.

## 3. Design rules, connectivity and fabrication data

I ran KiCad 10.0.9 ERC and PCB DRC on copies, checking saved fills and refilled zones with all track errors and schematic parity enabled. I also ran `make check`, compared the schematic net exports to the actual pads and checked a forced rebuild in a separate working copy.

| Check | [Preamp](../kicad/preamp.kicad_pcb) | [Power amp](../kicad/poweramp.kicad_pcb) |
|---|---:|---:|
| ERC violations | 0 | 0 |
| Unconnected pads | 0 | 0 |
| Copper shorts, spacing, drill, ring or edge errors reported | 0 | 0 |
| Other DRC errors | 0 | 12 |
| DRC warnings | 38 | 37 |
| Additional schematic parity findings | 96 | 74 |
| Board electrical footprints / pads checked | 89 / 174 | 64 / 121 |
| Outline | 150 × 92 mm | 125 × 126 mm |
| Plated hits including vias / nonplated holes | 310 / 2 | 290 / 4 |
| ZIP SHA-256 prefix | `0ce9887277aa` | `684442382711` |

- **All 12 errors** are the three intentional transistor/heatsink courtyard overlaps plus nine transistor pads inside those courtyards. The sink footprint describes a solid rectangular envelope. Physical access and insulation still need the checks above.
- Warnings comprise 36 and 21 library footprint differences, two preamp J1 silk-to-edge warnings and 16 power graphics overlaps including heatsink and C24 markings. The generator modifies pads, artwork and models. Its label check passed. Clean up silk and give the altered footprints stable library definitions for future revisions.
- Parity findings comprise 89 and 64 missing symbol fields such as SimRef or Spec, 4 and 3 BOM attribute differences, 1 and 3 duplicate MH references, and 2 and 4 extra mechanical/board footprints. The independent comparison found **no wrong connected pad net, missing electrical footprint or changed value**. J1 has an additional unused SN pad. Give mounting holes unique references and propagate the missing attributes to make parity usable as a release check.
- Bottom Q12/Q13 use the same drain, source and gate nets as the alternate Q1/Q2 in [MMBFJ201](https://www.onsemi.com/pdf/datasheet/mmbfj202-d.pdf) pin order. U1/U2 are OUT, GND, IN. Interboard signals, grounds and 36 V feeds agree. `make check` passed for the 27 and 19 simulation nets it compares. Its coverage omits parts of the real circuitry and it does not gate orders on DRC.
- The [standard OSH Park service](https://docs.oshpark.com/services/two-layer/) uses nominal 1.6 mm, 1 oz copper. Routing uses 0.5 and 1.2 mm tracks, minimum clearance rule 0.1524 mm, normal clearance 0.2 mm and edge rule 0.5 mm. OSH requires 0.1524 mm width and gap and 0.381 mm edge clearance. The 0.6 mm drills in 1.2 mm vias give a 0.30 mm ring. The minimum component ring is about 0.32 mm. OSH minimums are 0.254 mm drill and 0.127 mm ring. Pad mask openings have about 0.4 mm or more separation by bounding boxes aside from bridged JP12, above the 0.1016 mm web requirement. Some 0.10–0.12 mm silk strokes fall below the 0.127 mm recommendation but above the 0.0762 mm allowance for short graphics.
- Both [preamp](../kicad/fab/preamp.zip) and [power amp](../kicad/fab/poweramp.zip) ZIPs passed integrity checks and match the copies in `order/pcb`. Each has both copper, mask and silk layers, profile, PTH and NPTH drills and job data. Fresh exports from the saved boards matched plots and drills after timestamp normalization. Although `make stale` indicated regeneration based on timestamps, `FULL=1 make -B kicad/fab/preamp.zip kicad/fab/poweramp.zip` reproduced the routed geometry, pads, fills, profile and holes. Panel and support cut files also reproduced.
- At $5 per square inch for three copies, allow approximately **$229 for three sets**, using rectangular extents. The earlier $160 figure in [PLAN.md](../PLAN.md) is stale. No files were uploaded. After any fixes, review the actual OSH preview for dimensions, hole registration, both NPTH sets, bottom JFET orientation, JP12 bridge and legibility before payment.

## 4. What to buy or reserve separately

I checked [the Mouser upload](../kicad/mouser_order.csv) against [the BOM](../kicad/bom.csv), [extras](../kicad/extras.csv), [sourcing](../kicad/sourcing.csv), the copies in `order/parts` and a live Mouser lookup on 26 December. All 69 listed Mouser numbers matched their manufacturer part numbers and met the reported minimums, multiples and availability. **962 units in the CSV versus 352 budgeted for two amps** including the planned extras. The parts subtotal was about **$269.08** before tax, shipping or corrections. Stock and prices can move. SW2 had nine in stock. C25 was flagged NRND.

- The 35 header pins per amp fit the two ordered 40-way strips for two amps. The 100 shunts reflect an intentional purchasing floor. Only 22 are budgeted. There is no need for a third set of parts unless populating all three OSH sets.
- Add the actual DC-rated fuse cartridges, resolve the jack and matching plug, choose reverse protection and the Q5 fix, and confirm heatsink hardware. Revise socket quantities if direct soldering. Check the 36 V adapter's tolerance, polarity, fault mode and connector.
- Provide H1 hardware per amp (M4 × 16 screw, two nuts, washers and ring lug), six panel-to-frame fasteners, wiring, strain relief, sleeving and the two wire links. Include the driver and its mounting hardware if needed. The board and rib screws are accounted for separately.
- For the optional attenuator, provide S1 DPDT and S2 SPST switches, 6.8 Ω 50 W, 3.3 Ω 25 W and 1.5 Ω 25 W resistors, plate or sink, thermal interface, spacers and fasteners. Confirm dissipation under sustained clipping. [The plan](../PLAN.md) estimates an 85 K rise at 25 W with the simple plate. Avoid live switching under drive.
- Update the sources in [kicad/gen](../kicad/gen/) and the extras list for any revision. GUI-only edits can disappear on regeneration. Refresh BOM, plots, ZIPs, panel and order copies together, then repeat the checks.

## 5. First prototype after corrections

1. Fit Q12/Q13 underneath. Leave Q1, Q2, R41 and C27 empty. Keep JP12 bridged. C27 is marked “n.f.” in the BOM but lacks the formal DNP flag. Fit wire links R38 and R40 for the original voltage-feedback configuration unless the revised input protection specifies otherwise.
2. Close J9 and JP3/4/7/8/9/10/11. Leave JP1 open with the boards connected. Fit JP5 only of the JP5/JP6 pair. JP2 closed selects stiff supply, open selects sag. Confirm header polarity and shunts with the supply disconnected and capacitors discharged.
3. Assemble and check the isolated heatsinks. Verify device orientation, electrolytics, supply polarity, fuse path and resistance to ground. **Preset RV6 to maximum effective resistance** with a meter before fitting, nominally 500 Ω or 1120 Ω including R27. The design calls this clockwise. Check it physically. Start RV5 near center.
4. Bring up the power amp alone, input grounded, with a current-limited bench supply and an 8 Ω noninductive dummy load rated to handle clipping, e.g. 50 W with its specified cooling. Start at low voltage and about 100 mA limit, allow charging, watch the current, midpoint and both emitter resistors while raising the supply. Stop for persistent limiting, a railed midpoint, oscillation or rapidly rising bias. Discharge and verify the reservoir before touching connections.
5. At 36 V, center TP20 near half rail with RV5. Increase bias gradually with RV6 toward **8.25 mV across each 0.33 Ω resistor** for 25 mA (TP19 to TP20 and TP20 to TP21). Use a floating meter for these drops. Keep grounded scope clips on verified circuit ground. Iterate and recheck hot at idle and after drive. Check output DC after C24 settles. Verify warm stability before raising the limit for loaded tests.
6. Test the preamp separately with JP1 fitted, J10 unloaded and master down. Verify the regulators, filtered rail and drain trims. Power down, discharge, remove JP1 and connect J4–J6 and J5–J8. Scope startup and shutdown, hum, low-level square-wave response, clipping and recovery in both supply modes. Verify Q5 reverse voltage on the revised circuit, speaker power limit and temperatures in the actual enclosure before connecting the speaker.

This review covers the saved design, selected component drawings, supplier listings, fabrication data and numerical models. Physical fit, actual adapter behavior, acoustic performance, parasitic oscillation, fault clearing and thermal stability still require a first article. No boards, order files or cut files were changed.

## Changes made after this review (27 December 2026)

The findings above describe commit `7eeeb66`. These changes were then made in the generator, and the boards, panel, parts lists and renders rebuilt. Both boards route completely; the preamp has no rule errors and the power amp only the twelve heatsink courtyard errors described above.

| Finding | Change |
|---|---|
| Q5 reverse base-emitter voltage | D3, a 1N4148 from base to emitter beside Q5, on the board and in both power amp decks. [The check](../tools/check_overdrive.py) now gives 0.59 V with it and 7.56 V without, fails above 5 V, and runs in `make check`. |
| D1 relied on the adapter blowing F1 | D1 is now a series SB560 Schottky after J3, in the same footprint. It costs about 0.5 V of supply. |
| F1 had no fuse and no DC rating | Four Schurter 0001.2509 cartridges (300 V DC) are on the order. The holder still has no published DC rating. |
| J7 rated 24 V by its maker | Kept: the Switchcraft 712A stays, so that every part comes from Mouser. Its voltage rating for a 36 V supply is still to be confirmed with Switchcraft. The jack moved 4 mm along the panel, which leaves about 4.5 mm between its body and C26. |
| Lead sizes against holes | TO-126 holes 1.2 mm, TO-220 1.3 mm, test loops 1.05 mm, pot pins 1.1 mm. |
| J10 12 V pin after R20 | The pin now comes from U2's output, ahead of R20, and the note says 10 mA. |
| Decoupling | 100 nF film at U1 input (C29), U1 output and U2 input (C30), U2 output (C31), and from VCC to ground behind Q10's heatsink (C28). |
| Pot locating tab | A 3.0 x 1.8 mm slot under each pot hole. The pots are fitted without their washers. |
| SW2 over C19 | SW2 is 3 mm higher on the panel. |
| Shoulder washer sized for #4 | Aavid 7721-9PPSG, the one in the series listed for M3. Its 3.56 mm shoulder is close to the tab hole, so the dry fit still applies. |
| Stale text | OSH Park cost, the D1 notes and the J10 note are corrected in [PLAN.md](../PLAN.md), [design.md](design.md) and [wiring.svg](wiring.svg). C27 carries the not-fitted flag. |

Not changed: output short-circuit protection, power-on muting, a speaker power limit, base stoppers, the C20 socket, the heatsink fit checks and the rest of the dry-fit list. The speaker stays at 15 W in the documents because the owned driver is the older 15 W version.

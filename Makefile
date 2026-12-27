# Discrete 15: rebuild what is out of date, and collect the files to send out.
#
#   make            everything below that is out of date: schematics, boards, cut files,
#                   parts lists, the pictures in kicad/render, the wiring diagram and the
#                   simulation figures in plots/ (those need the `spice` conda environment)
#   make order      the same, then copy the files to send out into order/
#   make stale      list what is out of date, without building anything
#   make check      netlists against the simulation, silkscreen collisions,
#                   and Q5's reverse voltage with the preamp overdriven (needs ngspice)
#   make prices     look every price up again (needs the supplier keys)
#
# After a fresh clone, file times say nothing about what is newer, so the
# first "make" may rebuild things that were already current.

PY   := /usr/bin/python3
GEN  := kicad/gen
SCH  := kicad/preamp.kicad_sch kicad/poweramp.kicad_sch
FAB  := kicad/fab/preamp.zip kicad/fab/poweramp.zip
CUT  := amp_panel.svg brackets.svg test_stand.svg attenuator.svg
BUY  := kicad/bom.csv kicad/sourcing.csv kicad/mouser_order.csv
SPICE := conda run -n spice
PLOT := $(addprefix plots/preamp/,harmonics_vs_gain.png overdrive_waveforms.png stage2_bass_shelf.png tone_controls.png touch_response.png) \
        $(addprefix plots/poweramp/,clipping.png response_and_damping.png sag.png thd_vs_power.png) \
        plots/attenuator/attenuation.png $(addprefix data/,$(addsuffix /sim_summary.json,preamp poweramp attenuator))
REN  := kicad/render
RENDER   := --quality basic --background opaque
PIC_ASM  := $(addprefix $(REN)/,assembly_front.png assembly_rear.png test_stand_3d.png test_stand_panel_rear.png test_stand_panel_front.png)
PIC_CAB  := $(addprefix $(REN)/,cabinet_exploded.png cabinet_exploded_front.png cabinet_front.png cabinet_rear.png cabinet_rear_right.png cabinet_rear_straight.png)
PIC_FLAT := $(addprefix $(REN)/,amp_panel.png brackets.png test_stand.png attenuator.png)
PIC  := $(foreach b,preamp poweramp,$(REN)/$(b)_top.png $(REN)/$(b)_bottom.png $(REN)/$(b)_3d.png) \
        $(REN)/preamp_3d_bottom.png $(PIC_ASM) $(PIC_CAB) $(PIC_FLAT)

.PHONY: all order stale check prices
all: $(SCH) $(FAB) $(CUT) $(BUY) $(PIC) docs/wiring.svg $(PLOT)

# schematics
$(SCH) &: $(GEN)/build.py $(GEN)/schgen.py $(GEN)/sexpr.py
	cd $(GEN) && $(PY) build.py

# boards: place, route, silkscreen, legend, fab files for the board house
kicad/fab/%.zip: kicad/%.kicad_sch $(GEN)/layout.py $(GEN)/pcbgen.py $(GEN)/route.py $(GEN)/silk.py
	cd $(GEN) && $(PY) route.py $*

# laser cutting (cabinet.svg is drawn by hand and has no rule)
amp_panel.svg: $(GEN)/panel.py $(GEN)/layout.py $(GEN)/cutnote.py
	cd $(GEN) && $(PY) panel.py
brackets.svg: $(GEN)/brackets.py $(GEN)/layout.py $(GEN)/cutnote.py
	cd $(GEN) && $(PY) brackets.py
test_stand.svg: $(GEN)/teststand.py $(GEN)/brackets.py $(GEN)/layout.py $(GEN)/cutnote.py
	cd $(GEN) && $(PY) teststand.py
attenuator.svg: $(GEN)/attenuator.py
	cd $(GEN) && $(PY) attenuator.py

# parts
kicad/bom.csv: $(SCH) kicad/extras.csv $(GEN)/bom.py
	cd $(GEN) && $(PY) bom.py
kicad/sourcing.csv: kicad/bom.csv kicad/extras.csv tools/suppliers.py
	$(PY) tools/suppliers.py bom
kicad/mouser_order.csv: kicad/sourcing.csv tools/mouser_order.py
	$(PY) tools/mouser_order.py

prices:
	$(PY) tools/suppliers.py bom --refresh
	$(PY) tools/mouser_order.py

check: all
	cd $(GEN) && $(PY) check.py
	cd $(GEN) && $(PY) silk.py preamp && $(PY) silk.py poweramp
	$(PY) tools/check_overdrive.py

# pictures in kicad/render: the boards, the assembled panel and stand, the cabinet, the cut files
$(REN)/%_top.png $(REN)/%_bottom.png $(REN)/%_3d.png &: kicad/fab/%.zip
	kicad-cli pcb render --side top -w 1768 -h 1176 $(RENDER) -o $(REN)/$*_top.png kicad/$*.kicad_pcb
	kicad-cli pcb render --side bottom -w 1768 -h 1176 $(RENDER) -o $(REN)/$*_bottom.png kicad/$*.kicad_pcb
	kicad-cli pcb render --perspective --rotate "-45,0,25" --zoom 1.0 -w 1768 -h 1176 $(RENDER) -o $(REN)/$*_3d.png kicad/$*.kicad_pcb
$(REN)/preamp_3d_bottom.png: kicad/fab/preamp.zip
	kicad-cli pcb render --side bottom --perspective --rotate "35,0,20" --zoom 0.9 -w 1568 -h 784 $(RENDER) -o $@ kicad/preamp.kicad_pcb
$(PIC_ASM) &: $(FAB) amp_panel.svg $(GEN)/assembly.py $(GEN)/layout.py $(GEN)/brackets.py $(GEN)/teststand.py
	cd $(GEN) && $(PY) assembly.py
$(PIC_CAB) &: $(FAB) cabinet.svg $(GEN)/cabinet.py $(GEN)/assembly.py $(GEN)/attenuator.py $(GEN)/layout.py
	cd $(GEN) && $(PY) cabinet.py
$(REN)/amp_panel.png: WIDTH := 1973
$(REN)/brackets.png: WIDTH := 803
$(REN)/test_stand.png: WIDTH := 2107
$(REN)/attenuator.png: WIDTH := 1637
$(PIC_FLAT): $(REN)/%.png: %.svg
	inkscape --pipe --export-type=png --export-width=$(WIDTH) --export-background=white -o - < $< > $@

# simulation figures and the numbers the docs quote (needs ngspice, numpy and matplotlib:
# the `spice` conda environment). plots/tillman holds bench measurements and has no rule.
$(PLOT) &: tools/sim_figures.py $(wildcard sim/*.lib sim/preamp/*.cir sim/poweramp/*.cir sim/attenuator/*.cir)
	$(SPICE) python tools/sim_figures.py

# wiring diagram
docs/wiring.svg: $(GEN)/wiring.py $(GEN)/layout.py
	cd $(GEN) && $(PY) wiring.py

stale:
	@$(MAKE) -n all | grep -v "^make" || echo "nothing is out of date"

# The files to send out, copied into one folder (not kept in git: these are
# copies, and the originals above are the ones to trust).
order: all
	rm -rf order
	mkdir -p order/pcb order/laser order/parts
	cp $(FAB) order/pcb/
	cp amp_panel.svg order/laser/amp_panel_3mm_acrylic.svg
	cp brackets.svg order/laser/brackets_3mm_acrylic.svg
	cp test_stand.svg order/laser/test_stand_3mm_acrylic.svg
	cp cabinet.svg order/laser/cabinet_6.12mm_plywood.svg
	cp kicad/mouser_order.csv kicad/sourcing.csv kicad/bom.csv order/parts/
	@echo "order/ is ready:"; ls -1 order/*

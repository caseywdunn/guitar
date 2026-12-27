# Discrete 15: rebuild what is out of date, and collect the files to send out.
#
#   make            everything below that is out of date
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

.PHONY: all order stale check prices
all: $(SCH) $(FAB) $(CUT) $(BUY)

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

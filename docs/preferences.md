# Design preferences

Choices made for the Discrete 15 boards and their build, collected so that
later boards and later revisions follow the same rules. Each is a
preference stated during the project, not a law of board design. The
generator that applies them is `kicad/gen` (`layout.py`, `pcbgen.py`,
`route.py`, `silk.py`).

## What the board is for

The board should read almost like an educational demonstration of an
amplifier: clear at a glance, with the structure of the circuit visible on
the board itself. Clarity ranks above compactness. A board may grow a
little if that makes the layout conceptually cleaner, but only within what
the cabinet allows, and with the speaker magnet's clearance checked each
time a board gets deeper.

## Two typefaces, two readers

| Typeface | Reader | Used for |
|---|---|---|
| Plotter (KiCad's stroke font) | the person building or probing the board | part references, part values, test point names, pin names, patch area rails |
| Bold sans (Liberation Sans Bold) | someone examining or using the board | block names, control names (GAIN, TREBLE, BASS, MASTER), the board name and revision |

The typeface tells the reader which kind of information they are looking
at. Explaining text is never set in the plotter face, and part details are
never set in the bold face.

## Part references and values

- The **reference** (R12, C5) is printed beside the part, outside its
  outline, so it can still be read on a built board when probing.
- The **value** (10k, 22n) is printed inside the outline, where it guides
  assembly and is then covered by the part.
- Round electrolytic cans have outlines full of pads and polarity marks, so
  their value is printed outside, in small text against the reference,
  wherever there is room.
- Transistors and regulators carry their part number (J201, 2N3904, 78L12)
  in the same small text against the reference, wherever there is room. A
  diode's part number goes inside its outline, like a value.
- Where there is no room beside the part, the value goes in the nearest
  clear place in the same block with a lead line to the part. It never
  goes into another block, and it is left off sooner than placed where it
  could be read as another part's.
- The smallest text is 0.8 mm tall with a 0.13 mm stroke.
- Every value and part number is also on the bottom silkscreen and the
  printed legend, so one dropped for lack of room is not lost.
- The silkscreen should not be cluttered. If references and values do not
  both fit, open up the spacing before shrinking or dropping text.

## Blocks

- Each part of the circuit (supply, stage 1, stage 2, tone stack, follower,
  gain stage, and so on) sits in its own box on the top silkscreen.
- Box lines are thick, with rounded corners.
- The block's name is inside the box, at the top left.
- Names are short: "VOLTAGE AMP", not a list of everything inside.
- Boxes are evenly spaced, and no box touches another or a marking that
  belongs to something else.
- A block sits near what it serves: the supply block is beside the power
  input.

## Signal path

- Arrows show the signal path from block to block.
- Arrows are thick, with solid filled heads, not drawn in the plotter
  style.
- Each arrow runs from the edge of one box to the edge of the next: tail
  and head both touch.
- There is an arrow from the input into the first stage, and the last
  arrow points toward where the signal goes next (on the preamp, toward
  the power amp).
- The path does not cross itself.

## Insert points

- Insert points sit between blocks, beside the arrow they interrupt.
- Each insert's two pins are turned so that each is nearer the block it
  connects to.
- Inserts go after a coupling capacitor where the circuit allows, so the
  pins sit at 0 V.

## Silkscreen hygiene

- No marking over a pad, a drilled hole or a via.
- No marking over another marking, and no label stacked on another.
- No label hidden under a different part.
- The router keeps vias out from under titles, arrows, box lines and
  printed values, so these rules hold after routing.
- `kicad/gen/silk.py` checks all of this on both sides; a board is not
  finished until it reports no collisions.

## Identification and finish

- The board name, a revision letter (REV A, not a semantic version), the
  designer's name and the date are on the top silkscreen.
- A serial number box and BUILT and TEST check boxes are provided.
- Corners are rounded, on a radius concentric with the mounting holes
  where the hole positions allow.
- Controls carry human-readable names, not just references.

## Built for the bench

- Test points on transistor pins and supply rails, named for what they
  measure.
- Trimmers can be measured in place.
- Stage currents can be read without lifting parts.
- The board is easy to rework: sockets for parts likely to be changed,
  bridges that can be cut and re-closed with solder, spare positions, and
  patch areas of plated holes with ground and supply rails.
- The two boards follow the same conventions.

## Parts and ordering

- Mouser is the main supplier.
- Part details such as pinouts are taken from datasheets, never guessed.
- All electrolytics are rated 50 V.
- Parts are bought for two amps. Inexpensive parts (small capacitors,
  quarter-watt resistors and the like) are rounded up to a price break, to
  keep spares for other projects.

# Build records

One file per built device: what was built, how it measured, and what was
changed on it. Design documentation stays in `PLAN.md` and `docs/`; this
folder holds what individual units actually did on the bench.

## Naming

`<board>-<id>.md`, where `<id>` is the serial number on the board's label,
or `bb<n>` for a breadboard build.

| File | Device |
|---|---|
| [preamp-bb1.md](preamp-bb1.md) | Preamp, first breadboard build, December 2026 |

Add a row here for each new device.

## What goes in a record

Start from [TEMPLATE.md](TEMPLATE.md). Each record has the same sections,
so devices can be compared:

1. **Identity**: board, revision, serial, date built, what differs from the
   BOM.
2. **Parts fitted that vary**: the JFETs and any other selected or trimmed
   parts, with their individual measurements.
3. **Settings**: trimmer targets and the values they ended at.
4. **Measurements**: dated, each with its test conditions.
5. **Findings and changes**: what was learned, and any rework done to this
   unit.
6. **Open items**.

Record dates as written on the day. Append new sessions below earlier ones
and leave earlier results in place, so the record shows the device's
history.

Raw captures (waveforms, sweeps, screenshots) go in `data/<file name>/` and
`plots/<file name>/`, for example `data/preamp-bb1/`, and are linked from
the record.

Photos go in `builds/photos/<file name>/`, resized to 1600 pixels on the
long side and saved without the camera's metadata (phone photos carry the
location).

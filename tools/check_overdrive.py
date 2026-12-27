"""Check Q5's reverse base-emitter voltage with the preamp overdriving the power amp.

    python3 tools/check_overdrive.py        (ngspice on PATH, or in the conda env "spice")

Joins the two simulation decks at the master wiper, leaving both files untouched: the
preamp's 56k bench load and the power amp's signal source are removed, and R20/C16 are
added after an ideal 12 V regulator. The PNP called Q1 in poweramp.cir is Q5 on the
board; its limit is 5 V and its model does not simulate base-emitter breakdown. D3
(Dbe in the deck) clamps it. The last row removes D3 to show what it prevents.
Exits with an error if any row with D3 fitted exceeds the limit.
"""

from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

SIM = Path(__file__).resolve().parents[1] / "sim"
LIMIT = 5.0     # 2N3906 emitter-base rating, volts
NGSPICE = ["ngspice"] if shutil.which("ngspice") else ["conda", "run", "-n", "spice", "ngspice"]


def circuit(name):
    path = SIM / name / (name + ".cir")
    net, sep, _ = path.read_text().partition(".control")
    if not sep:
        raise ValueError(f"Unexpected deck format in {path}")
    return net


def replace_line(net, prefix, new):
    lines = net.splitlines()
    indices = [i for i, line in enumerate(lines) if line.startswith(prefix)]
    if len(indices) != 1:
        raise ValueError(f"Expected one line starting with {prefix!r}")
    lines[indices[0]] = new
    return "\n".join(lines) + "\n"


def deck(peak, speaker=False, clamp=True):
    # Keep the common libraries at top level. Use the actual input network
    # instead of the preamp's 56k bench load. All pot positions are electrical.
    pre = circuit("preamp")
    for prefix in (".include ../sources.lib", ".include ../models.lib", "Rpa_in "):
        pre = replace_line(pre, prefix, "")
    pre = replace_line(pre, ".param gpos=", ".param gpos=1")
    pre = replace_line(pre, ".param master=", ".param master=1")
    pre = replace_line(pre, ".param vin=", f".param vin={peak}")
    pre = replace_line(pre, "V12 ", "V12 reg12 0 12\nR20 reg12 v12 220\nC16 v12 0 100u")
    power = replace_line(circuit("poweramp"), "Vin ", "")
    if speaker:
        power = replace_line(power, "Rload spk 0 8", "Xspeaker spk 0 SPEAKER8")
    if not clamp:
        power = replace_line(power, "Dbe ", "")
    measures = "" if speaker else "let watts = v(spk)^2 / 8\nmeas tran p8 avg watts"
    return f"""{power}
.subckt preamp out
{pre}
.ends
Xpre in preamp
.control
tran 2u 120m 100m 2u
let reverse = v(b1)-v(e1)
meas tran q5_reverse max reverse
{measures}
quit
.endc
.end
"""


def simulate(net):
    with tempfile.TemporaryDirectory() as tmp:      # a file, since conda run does not pass stdin on
        path = Path(tmp) / "overdrive.cir"
        path.write_text(net)
        result = subprocess.run(NGSPICE + ["-b", str(path)], cwd=SIM / "poweramp",
                                text=True, capture_output=True)
    values = dict(re.findall(r"^(q5_reverse|p8)\s*=\s*([-+.0-9eE]+)",
                             result.stdout, re.MULTILINE))
    if (result.returncode or "aborted" in result.stderr.lower()
            or "q5_reverse" not in values or ("meas tran p8" in net and "p8" not in values)):
        raise RuntimeError(result.stdout + result.stderr)
    return {key: float(val) for key, val in values.items()}


if __name__ == "__main__":
    print("1 kHz at pickup generator, gain and master full, 100-120 ms")
    print("Generator    Load      D3        Q5 peak V(B)-V(E)    Mean load power")
    bad = 0
    for peak, speaker, clamp in [(0.05, False, True), (0.3, False, True),
                                 (0.3, True, True), (0.3, False, False)]:
        v = simulate(deck(peak, speaker, clamp))
        over = v["q5_reverse"] > LIMIT
        bad += over and clamp
        flag = f" > {LIMIT:g} V" if over else ""
        watts = f"{v['p8']:.2f} W" if "p8" in v else "n/a"
        print(f"{peak:.2f} Vpk     {'speaker' if speaker else '8 ohm':<9} "
              f"{'fitted' if clamp else 'removed':<8}  {v['q5_reverse']:.2f} V{flag:<10}   {watts}")
    if bad:
        sys.exit(f"Q5 reverse base-emitter voltage exceeds {LIMIT:g} V with D3 fitted")

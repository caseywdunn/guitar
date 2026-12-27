"""Screen Discrete 15 Rev A for reverse bias at the power amp input.

Run with ngspice on PATH, e.g. conda run -n spice python tools/check_overdrive.py.
Uses the two simulation decks, leaving both untouched. The PNP called Q1 in
poweramp.cir is Q5 on the PCB. Its model does not simulate B-E avalanche.
"""

from pathlib import Path
import re
import subprocess

SIM = Path(__file__).resolve().parents[1] / "sim"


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


def deck(peak, speaker=False, clamp=False):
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
    # This optional diode is a simulation experiment only.
    if clamp:
        power += ".model Dtest D(is=3n n=1.9 rs=.6 cjo=3p)\nDbe b1 e1 Dtest\n"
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
    result = subprocess.run(["ngspice", "-b"], input=net, cwd=SIM / "poweramp",
                            text=True, capture_output=True)
    values = dict(re.findall(r"^(q5_reverse|p8)\s*=\s*([-+.0-9eE]+)",
                             result.stdout, re.MULTILINE))
    if (result.returncode or "aborted" in result.stderr.lower()
            or "q5_reverse" not in values or ("meas tran p8" in net and "p8" not in values)):
        raise RuntimeError(result.stdout + result.stderr)
    return {key: float(val) for key, val in values.items()}


if __name__ == "__main__":
    print("1 kHz at pickup generator, gain and master full, 100-120 ms")
    print("Generator    Load      Clamp    Q5 peak V(B)-V(E)    Mean load power")
    for peak, speaker, clamp in [(0.05, False, False), (0.3, False, False),
                                 (0.3, True, False), (0.3, False, True)]:
        v = simulate(deck(peak, speaker, clamp))
        flag = " > 5 V" if v["q5_reverse"] > 5 else ""
        watts = f"{v['p8']:.2f} W" if "p8" in v else "n/a"
        print(f"{peak:.2f} Vpk     {'speaker' if speaker else '8 ohm':<9} "
              f"{'trial' if clamp else 'none':<7}  {v['q5_reverse']:.2f} V{flag:<10}   {watts}")

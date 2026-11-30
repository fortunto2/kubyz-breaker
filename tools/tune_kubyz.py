"""Tune the kubyz breaks so the whole bank sounds in one key at one working tempo.

A break on the FM-1 repitches with the tempo: played at T it moves by 12*log2(T/bpm) semitones. So each file is
shifted in advance (rubberband, length kept) by 12*log2(bpm/T) plus whatever brings its own drone to the target,
wrapped to +-6 st. At T = 120 BPM every break below then sounds in C# -10c, the reed of the Bashkir/Tatar kubyz
(68.93 Hz); the kick's TAIL NOTE goes to G#1, its fifth.

    python3 tools/tune_kubyz.py            # breaks/kubyz_raw/*.wav -> breaks/kubyz/*.wav + TUNING.json

The per-file offset (DRONE) is measured: Tatar takes are C# -10c already (0), Yakut ones F#2 -15c (-4.95).
"""
import json
import math
import re
import subprocess
from pathlib import Path

TEMPO = 120.0
ROOT = Path(__file__).resolve().parent.parent / "breaks"
DRONE = {"yakut-": -4.95}          # file-name prefix -> semitones from its drone to C# -10c


def bank():
    """file -> bpm, from the KUBYZ lines of breaks.txt (on or off)."""
    out = {}
    for line in (ROOT / "breaks.txt").read_text().splitlines():
        m = re.match(r"^[*-]=?\s+kubyz/(\S+)\s+([\d.]+)", line)
        if m:
            out[m[1]] = float(m[2])
    return out


def shift(name, bpm):
    s = 12 * math.log2(bpm / TEMPO) + next((v for k, v in DRONE.items() if name.startswith(k)), 0.0)
    return round((s + 6) % 12 - 6, 2)


if __name__ == "__main__":
    shifts = {}
    for name, bpm in bank().items():
        s = shifts[name] = shift(name, bpm)
        src, dst = ROOT / "kubyz_raw" / name, ROOT / "kubyz" / name
        subprocess.run(["rubberband", "-q", "-3", "-F", "-p", f"{s:.3f}", str(src), str(dst)], check=True)
        print(f"  {name:36s} {bpm:7.2f} BPM  {s:+.2f} st")
    (ROOT / "kubyz" / "TUNING.json").write_text(
        json.dumps({"tempo": TEMPO, "target": "C# -10c", "shift_st": shifts}, indent=1) + "\n")

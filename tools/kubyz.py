#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["mido", "python-rtmidi"]
# ///
"""KUBYZ BREAKER over USB MIDI: what the FM-1 plays, and the KUBYZ knobs, FX, breaks and transport from a computer
(or from an agent: skills/kubyz-breaker/SKILL.md). Close web editors and other MIDI apps first: one client at a time.

    kubyz.py status                     transport, tempo, pattern, break
    kubyz.py mode [NAME|N]              the KUBYZ mode (no argument: the list)
    kubyz.py set span|length|space|vowel N
                                        span/space/vowel 0..100, length 0 1/8, 1 beat, 2 half a bar, 3 a bar
    kubyz.py fx [off|on|toggle] [SLOT]  the FX chain's four slots (SLOT 1..4, all without)
    kubyz.py break N                    pick break N (1-based, as the screen counts)
    kubyz.py play                       PLAY / STOP (a toggle, as the button)
    kubyz.py drop P                     while playing: drop into pattern P (1..64) with its build

Settings changed here are the FM-1's own: SAVE on the FM-1 keeps them.
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "base/tools"))
import fm1ports  # (fm1-base's: finds the FM-1 by its SysEx handshake)

HDR = [0x7D, 0x43, 0x48]
ED_X = 13
MODES = ["rave", "tight", "bounce", "garage", "house", "deep", "dub", "phrase", "breath", "ambient", "drift",
         "sparse", "whole"]  # (app/ui/main.c KZ_MODE, same order)
KNOBS = ["span", "length", "space", "vowel"]
FX = ["EMPTY", "FILTER", "CRUNCH", "DRIVE", "PUNCH", "FLANGER", "RING", "TREMOLO", "REVERB", "DELAY", "EQ", "TAPE",
      "MBCOMP", "CLIP"]


def pack7(b):
    out = []
    for i in range(0, len(b), 7):
        g = b[i:i + 7]
        out.append(sum(((v >> 7) & 1) << j for j, v in enumerate(g)))
        out += [v & 0x7F for v in g]
    return out


def unpack7(p):
    u = []
    for i in range(0, len(p), 8):
        for j in range(1, 8):
            if i + j < len(p):
                u.append(p[i + j] | ((p[i] >> (j - 1)) & 1) << 7)
    return bytes(u)


class Link:
    def __init__(self):
        import mido
        self.mido = mido
        self.inp, self.out, self.name = fm1ports.connect(mido=mido)

    def ask(self, data, timeout=2.0):
        for _ in self.inp.iter_pending():
            pass
        self.out.send(self.mido.Message("sysex", data=HDR + [ED_X] + pack7(list(data))))
        end = time.time() + timeout
        while time.time() < end:
            for m in self.inp.iter_pending():
                d = list(m.data) if m.type == "sysex" else []
                if d[:3] == HDR and len(d) > 4 and d[3] & 0x3F == ED_X:
                    return d[4], unpack7(d[5:])
            time.sleep(0.002)
        raise TimeoutError("no answer from the FM-1 (is it running KUBYZ BREAKER?)")


def op(ln, o, v):
    code, _ = ln.ask([8, o, v & 0xFF, v >> 8 & 0xFF])
    return code


def status(ln):
    _, d = ln.ask([1, 0, 0, 0, 0, 0], timeout=1.0)
    print(f"{'PLAYING' if d[2] else 'stopped'}  {(d[3] | d[4] << 8) / 10:.1f} BPM  pattern {d[10] + 1}  "
          f"break {d[6] + 1} of {d[7]}  bar {d[29] | d[30] << 8}")


def fx(ln, how=None, slot=None):
    if how is not None:
        op(ln, 6, (0xFF if slot is None else slot - 1) | {"off": 0, "on": 1, "toggle": 2}[how] << 8)
    _, d = ln.ask([9, 0, 0, 0, 0, 0])
    g = 3 + 16 * 27 + 3
    if not d or d[0] != 9 or len(d) < g + 4:
        sys.exit("no FX slots in the reply")
    print("  ".join(f"{q + 1}:{FX[d[g + q] & 0x7F] if (d[g + q] & 0x7F) < len(FX) else '?'}"
                    + (" on" if d[g + q] & 0x80 else " off") for q in range(4)))


def main():
    a = [x.lower() for x in sys.argv[1:]]
    if not a or a[0] in ("-h", "--help", "help"):
        sys.exit(__doc__)
    if a[0] == "mode" and len(a) == 1:
        print("  ".join(f"{i}:{m}" for i, m in enumerate(MODES)))
        return
    ln = Link()
    if a[0] == "status":
        status(ln)
    elif a[0] == "mode":
        n = int(a[1]) if a[1].isdigit() else MODES.index(a[1])
        op(ln, 7, 4 | n << 8)
        print("mode", MODES[n])
    elif a[0] == "set" and len(a) == 3 and a[1] in KNOBS:
        op(ln, 7, KNOBS.index(a[1]) | int(a[2]) << 8)
        print(a[1], a[2])
    elif a[0] == "fx":
        fx(ln, a[1] if len(a) > 1 else None, int(a[2]) if len(a) > 2 else None)
    elif a[0] == "break" and len(a) == 2:
        op(ln, 2, int(a[1]) - 1)
        status(ln)
    elif a[0] == "play":
        op(ln, 3, 0)
        status(ln)
    elif a[0] == "drop" and len(a) == 2:
        op(ln, 5, int(a[1]) - 1)
        print("drop to pattern", a[1])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

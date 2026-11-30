---
name: kubyz-breaker
description: Play and tune an M-VAVE FM-1 running KUBYZ BREAKER from Claude Code over USB MIDI - read what it plays, pick a KUBYZ mode (rave to ambient), bend its knobs, switch FX, breaks, PLAY and drops. Use when the user says "kubyz breaker", "FM-1", "make it more ambient / house / dub", "longer pieces", "turn the FX off", "next break", or wants an agent to jam along.
---

# KUBYZ BREAKER from Claude

The FM-1 answers SysEx over USB. `tools/kubyz.py` (in this repository, run with `uv run`) is the whole interface:

```bash
uv run tools/kubyz.py status          # PLAYING 120.0 BPM pattern 4 break 3 of 9 bar 17
uv run tools/kubyz.py mode            # the 13 modes
uv run tools/kubyz.py mode dub        # a whole recipe at once
uv run tools/kubyz.py set length 3    # 0 1/8, 1 beat, 2 half a bar, 3 a bar
uv run tools/kubyz.py set space 40    # % of the pieces that become rests
uv run tools/kubyz.py fx off          # all four FX slots
uv run tools/kubyz.py break 5
uv run tools/kubyz.py play            # a toggle, as the button
uv run tools/kubyz.py drop 12         # while playing: into pattern 12 with its build
```

## Picking a mode by what the user asks

| They say | Mode |
|---|---|
| hard, fast, rave, 140+ | `rave` (16ths, as LOAF BREAKER) or `tight` |
| groove, bounce, garage | `bounce`, `garage` |
| house, deep | `house`, `deep` |
| dub, space, room | `dub`, `sparse` |
| melodic, phrases | `phrase` |
| ambient, slow, drone | `breath`, `ambient`, `drift`, `whole` |

Then bend: `span` (how often a long piece plays, %), `length`, `space`. `vowel` (0..100) makes the generator's swaps
keep the same vowel.

## Rules

- **One MIDI client at a time.** Close web editors, the Firmware Hub, DAWs holding the port.
- **Hands off while a person plays.** Read `status` twice a few seconds apart: a changing bar means someone plays;
  ask before changing what they hear.
- A setting changed here is the FM-1's own until it is switched off; SAVE on the FM-1 keeps it.
- On the FM-1 itself the same four knobs are on PERFORM (K1 MODE, K2 SPAN, K3 LENGTH, K4 SPACE); FX held gives
  PERFORM's own knobs back.

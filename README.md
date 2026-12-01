<p align="center"><img src="docs/img/kubyz/icon.png" alt="KUBYZ BREAKER" width="280"></p>

<h1 align="center">KUBYZ BREAKER</h1>
<p align="center"><b>A break chopper for the M-VAVE FM-1, played on the Bashkir kubyz.</b><br>
Long melodic pieces, rests, vowels. Ambient, deep house, dub, breaks, rave.</p>

<p align="center">
<a href="../../releases/latest"><b>Download</b></a> ·
<a href="https://soundcloud.com/rust-salavatov/sets/kubyz-breaker"><b>Listen: the album</b></a> ·
<a href="https://fortunto2.github.io/kubyz-breaker/emu/"><b>Try it in the browser</b></a> ·
<a href="https://fortunto2.github.io/kubyz-breaker/install/">Install</a> ·
<a href="#the-sound-pack">Sound pack</a> ·
<a href="https://apps.apple.com/app/jaw-harp-synth/id6758465213">iPhone app</a> ·
<a href="https://github.com/fortunto2/superduper-dsp">Kubyz plugin</a>
</p>

<p align="center">
<a href="../../releases/download/v1.0.4/kubyz-breaker-video.mp4"><img src="docs/img/kubyz/video.jpg" alt="Watch: the FM-1 playing KUBYZ BREAKER, with its screen (30 s)" height="242"></a>
<a href="https://soundcloud.com/rust-salavatov/sets/kubyz-breaker"><img src="docs/img/kubyz/album.jpg" alt="Listen: KUBYZ BREAKER, the album on SoundCloud" height="242"></a>
<br><sub>▶ the FM-1 with its screen, 30 s · the album, 13 tracks on SoundCloud</sub>
</p>

The kubyz is a Bashkir mouth harp: one steel reed, and the mouth shapes the sound into vowels. Its playing sits on
one note and moves by its overtones. Chopped into 16ths like an Amen, all of that is lost: you only hear clicks.

KUBYZ BREAKER is a fork of [LOAF BREAKER](https://github.com/FLEXOR-R/loaf-breaker) by FLEXOR. It swaps the record
breaks for recordings of a real kubyz and adds a way of playing them that lets the reed ring.

**What is different from LOAF BREAKER**

| | LOAF BREAKER | KUBYZ BREAKER |
|---|---|---|
| Breaks | Amen and record breaks | 10 recordings of a real kubyz (Tatar, Bashkir, Yakut), the author's own, a free royalty-free sound pack |
| Main page knobs | GATE, break and drum filters | **KUBYZ mode**: 13 modes from RAVE to AMBIENT, SPAN, LENGTH, SPACE (hold FX for the old knobs) |
| Slices | 16ths, rearranged by the generator | long pieces (an 8th up to a bar), rests, swaps only between slices with the same **vowel** |
| Tuning | as recorded | every break in C# at 120 BPM, the reed's note; the kick's tail on G#1 |
| Patterns | empty | 64 built in, made on the kubyz |
| Kick styles | 9 | + KUBYZ, KUBYZ DEEP, KUBYZ DUB |
| USB audio | stereo | 4 channels: master + dry break and drum stems |
| Engine | | kick synth on the second core (no crackle), SAVE without a click |
| Control | | `tools/kubyz.py` and a Claude Code skill over USB MIDI |
| Look | LOAF LORD | kubyz icon, own name and identity `FM-1_8712` |

## Hear it

**[KUBYZ BREAKER, the album on SoundCloud](https://soundcloud.com/rust-salavatov/sets/kubyz-breaker)**: 13 tracks
made on the FM-1 with this firmware.

**[The FM-1 playing it, with its screen](../../releases/download/v1.0.4/kubyz-breaker-video.mp4)** (30 s: three breaks, four modes, a drop).

Three live takes from the FM-1, 30 s each, with the break and drum stems drawn under the master:
[take 1](../../releases/latest/download/demo-1.mp4) · [take 2](../../releases/latest/download/demo-2.mp4) ·
[take 3](../../releases/latest/download/demo-3.mp4).

<p align="center"><img src="docs/img/kubyz/screens.png" alt="KUBYZ BREAKER's screens: the splash, PERFORM playing a kubyz break in RAVE, DUB, AMBIENT and WHOLE, a white key held, a factory pattern, the KICK menu" width="760"></p>

## What it adds

**KUBYZ mode** (HOME, right after PERFORM). K1 picks one of 13 modes. Each mode is a whole recipe: how often a long
piece plays, how long it is, how much silence is left, and whether swaps keep the same vowel.

| Mode | Pieces | Feel |
|---|---|---|
| RAVE | 16ths | as LOAF plays them |
| TIGHT | an 8th now and then | rave with air |
| BOUNCE, GARAGE | a beat | groove, GARAGE with gaps |
| HOUSE, DEEP, DUB, PHRASE | half a bar | DUB leaves the most room |
| BREATH, AMBIENT, DRIFT | a bar | DRIFT is half silence |
| SPARSE | a beat | single beats in silence |
| WHOLE | a bar, always | the kubyz played through |

K2 to K4 bend the mode (SPAN, LENGTH, SPACE). The same four knobs are on PERFORM, the main page; hold FX to turn
PERFORM's own (GATE, the break and drum filters, HOME K4). PRESETS keeps picking patterns. The pieces never slow down: a longer
piece of the recording plays, at its own pitch.

**64 patterns built in.** A new FM-1 (and RESET ALL) starts with the author's 64 patterns: drums for breakbeat, jungle,
four on the floor and half-time, break chops, the kubyz played through. They come from a backup of his FM-1
(`tools/make_factory_pats.py`, 3.8 KB packed). Patterns already saved on an FM-1 (from LOAF BREAKER, say) are kept:
RESET ALL brings the built-in ones.

**Vowels.** Each slice is sorted by its formants into three vowel classes when the break loads. With VOWEL up, the
generator swaps a slice only for one that "says" the same vowel, so the phrase stays a phrase.

**Kick styles for the kubyz** (ARP › ASSIGN, PRESETS): KUBYZ, KUBYZ DEEP and KUBYZ DUB put the break filter, the slice
GATE, the sub's decay, a clean gliding sub or the reverse bass on SEL + K1..K4.

**Stems over USB.** The FM-1 records as a 4-channel audio interface: 1-2 the master, 3 the break (and what the keys
play), 4 the drums. Both stems are dry, taken before the effects.

**Tuned breaks.** All built-in breaks are tuned so that at 120 BPM they sound in C# (-10 cents), the reed's own note.
The kick's tail note is G#1, so kick and kubyz agree.

**Steadier engine.** The kick's synth runs on the FM-1's second core. The render had been running out of time,
which gave crackles. SAVE fades the sound out around the flash write, so saving while playing no longer clicks.

## Install

1. Download `kubyz-breaker-*.fwsc` from [Releases](../../releases/latest).
2. Close every browser tab that uses MIDI (web editors, the Firmware Hub).
3. Install it with [the web installer](https://fortunto2.github.io/kubyz-breaker/install/) (Chrome or Edge), fm1-base's or M-Flasher.

Identity `FM-1_8712…`. Going back to LOAF BREAKER or any other firmware works the same way.

## The sound pack

`kubyz-breaker-sounds-*.zip` on the releases page has every kubyz recording behind the firmware as WAV, the raw takes
and the tuned breaks, with tempo and bars in the names. They are free to use in your own music,
commercial included, under the [KUBYZ BREAKER Sound License](breaks/LICENSE.md): credit "kubyz recordings by RUST";
don't resell them as a pack, and don't register them with Content ID or any fingerprint system. All of them are
the author's own playing (Tatar, Bashkir and Yakut kubyz). See [`breaks/PROVENANCE.md`](breaks/PROVENANCE.md).

## Play it from Claude

`tools/kubyz.py` drives the FM-1 over USB MIDI: status, the KUBYZ mode and knobs, the FX slots, breaks, PLAY and
drops (`uv run tools/kubyz.py mode dub`). [`skills/kubyz-breaker`](skills/kubyz-breaker/SKILL.md) is a skill for
Claude Code built on it: say "make it more ambient" and it picks the mode. Install it by copying the folder to
`~/.claude/skills/`.

## The kubyz elsewhere

- **iPhone: [KubizBeat](https://apps.apple.com/app/jaw-harp-synth/id6758465213)**, a kubyz you play on the screen.
- **DAW plugin: SuperDuper Kubyz** in [superduper-dsp](https://github.com/fortunto2/superduper-dsp), a CLAP/VST3
  instrument. It models the reed and the mouth: a synthesis, no samples.

## Credits and licence

Code: [MPL-2.0](LICENSE), as the projects it comes from.
- KUBYZ BREAKER: fortunto2.
- [LOAF BREAKER](https://github.com/FLEXOR-R/loaf-breaker) by FLEXOR. Its manual still covers most of the machine:
  [docs/LOAF_README.md](docs/LOAF_README.md).
- [CHOPPAH](https://github.com/profikid/fm1-break-choppah) by Laurens Profittlich.
- [fm1-base](https://github.com/charlesvestal/fm1-base) by Charles Vestal, and felucca-bsp, from Felucca by Leo
  Kuroshita (Hügelton Instruments).

Sounds: the [KUBYZ BREAKER Sound License](breaks/LICENSE.md), see above (v1.0.0-1.0.2 copies stay CC BY 4.0). The icon comes from KubizBeat's app icon.

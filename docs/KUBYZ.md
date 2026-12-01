# LOAF KUBYZ: what this fork changes, and why

Fork of LOAF BREAKER 0.9.101 (FLEXOR-R/loaf-breaker, MPL-2.0), branch `kubyz`, identity FM-1_262300. Built and
flashed from fm1-lab (`make loaf`, `make loaf-flash`); every install is a line in fm1-lab's `state/installs.jsonl`
(kubyz1..kubyz7 on 29 Nov 2026).

## Break bank
- Built in: our own kubyz takes only (TATAR 101/104/105/B112/A121/162/187, YAKUT 127/160), tuned so that at
  120 BPM every break sounds in C# -10c (the reed). `tools/tune_kubyz.py` (fm1-lab `make loaf-tune`). TATAR A 121
  and B 112 at 44.1 kHz (`NNNNNHz` in `breaks/breaks.txt`), the rest 22.05 kHz.
- User area (232 KB, 5 breaks: KUBIZ TATAR, BASHKIR 171/134/122/160) is sent from the Breaks page:
  `breaks/kubyz_user/README.md`. Kick TAIL NOTE G#1.

## USB recording
| | |
|---|---|
| Channels | 4: 1-2 master, 3 BREAK (the break and what the keys played of it), 4 DRUMS (kick, snare, hat, clap, room) |
| Stem level | dry, before the mix chain, `ST_LEVEL` 0.25 (-12 dB) |
| Master level | full whenever a computer is connected (`plat_usb_audio_full(1)` in `spk_poll`): MASTER only moves the speaker and the headphones |
| Ring | `FM1B_UAC_DEEP 1` (app.h): a block more in hand, +5.8 ms latency |

### Clicks were the USB ring, not the CPU (measured 29 Nov 2026)
- Symptom: crackle in FM1 Catch takes, never on the FM-1's own output.
- In the files, every channel at once repeated one frame for ~a block (204..334 samples), 70..465 times a minute in
  takes from 19:11 on, none before. Holds of the same value with a jump after; not clipping (peaks -28 dBFS).
- The FM-1 itself was never late: `base/tools/fm1_remote.py log` -> `late 00000000`.
- fm1-base `bsp/chip/usb.c`: the default ring lasts only while a render takes under ~40 % of its block; past that
  the packets repeat their last frame. LOAF's renders take more.
- Fix: `FM1B_UAC_DEEP 1`. After: 0 holds in an 80 s and a 118 s take.
- Cutting 8 channels to 4 first lowered it (~200 -> ~72/min) but did not end it.

Detector (numpy, over `<take>.stems.wav` read as int16): frames equal to the previous frame on every channel while
any channel is nonzero, in runs of >= 100 samples.

### The crackle was the render over its time (kubyz12i, 30 Nov 2026)
- Symptom: crackle in the headphones every bar or two, worse after a break change; Catch saw runs of repeated frames
  at the same 16th each bar (P25: 13.5), 66 runs in 46 s.
- Measured with the render profiler (`ED_X 9`: per 16th the worst block, by stage; reads and clears): the render took
  80-100 % of its 5.8 ms block; the snare steps went over. The kick's synth alone was 1.7 ms of every block, the
  drums 0.5-1.4 ms, the FX chain 0.75-1.5 ms; stems ~70 us and STEREO ~65 us (not the cause). The FX chain shed a
  slot on overload and took it back 2 s later, so the overload came back every bar or two.
- The core: a float compare and its branch cost as much as a divide (~90 cycles at 360 MHz, measured with
  interrupts on; ~11 with them off: the nested 10 kHz tick inflates every measure). Code from RAM instead of the
  flash gained ~3 %: the work is the arithmetic, not the fetches.
- Fix (kubyz12i): the kick's synth runs on the second core (`cpu2 = true`, `cpu2_fallback = true`: a unit whose
  second core misreads goes on with one) while the first renders the other drums; `brk_absf` and `brk_sin_turns`
  without compares; a kick layer at level 0 or died away is not computed.
- After: worst block 89 %, average 79 %, the FX chain never sheds (MBCOMP and DELAY on), 0 repeated-frame runs in
  a 270 s jam (6 patterns, a drop, BASHKIR 160). The second core: 0 misreads.
- Read it: `uv run --with mido --with python-rtmidi python3 ../../tools/render_prof.py SECONDS [nostop]` (fm1-lab; the reply's
  layout is in `prof_read`, app.c).


**kubyz12j (review fixes, 30 Nov 2026).** Three changes, all found in review:
- If the second core is given up mid-job, that block's kick now goes out silent. It used to be rendered again on this
  core, and `kick_render` advances the voices, so a partly run job would have played the block twice.
- A kick layer routed through KFX_FILTER is no longer switched off when its envelope dies, so the resonance keeps
  ringing.
- The profiler's kick column is now stamped after the wait, so it includes the time spent waiting for the second core.

kubyz12i renders are not bit-exact with earlier builds: the new sine differs from the old one by up to 7.7e-7.
Measured on 12j: 0 holds in 242 s across 7 patterns. Worst block 5076 of 5805 us (87 %), average 80 %, FX shed 0,
cpu2 gave_up 0, misreads 0.

**kubyz12k (30 Nov 2026).** Two changes:
- `ED_X 8 op 6`, v = slot (0-3, or 0xFF for all) | how << 8 (0 off, 1 on, 2 toggle), switches the FX chain's slots
  on and off over SysEx (fm1-lab `tools/fx.py off|on|toggle [slot]`). It changes the setting the FX key changes, so
  SAVE keeps it.
- In LAB CLEAN the kick layer gate's threshold now follows the layer's 1/SUB gain.

A/B on the device, 12h rebuilt from 3b31a13 against 12k, P1 + BASHKIR 134, 20 s each: master, BREAK, bands and crest
all match within 0.1 dB, and the slices last the same (-20 dB in 195 ms). So the render work did not change the sound.
What makes the breaks ring long is the FX chain. With MBCOMP + DELAY on, the master has 49 hits and -20 dB takes
~1 s. With all slots off it has 90 hits and the master decays with the slices (195 ms).

**kubyz12l (30 Nov 2026): SAVE without the click.** A flash write stalls the render, and while it does the output
ring repeats whatever it held. Saving while stopped therefore clicked too, because the FX tails were still sounding.
Every save (the SAVE key, the autosave, SysEx ED_ACT 3) now goes through `store_quiet()`:
1. `hush` fades the master and the stems out over two blocks.
2. It waits until 4 blocks have rendered at zero (250 ms at most).
3. It writes, then fades back in.

12k with two SysEx saves while playing showed nothing in the USB take (0 holds, 0 jumps), so the click was on the
FM-1's own output. Checked by ear on 12l (the author): SAVE is clean.

**kubyz12m (30 Nov 2026): HOME › GENERATOR › KUBYZ.** Press HOME again on GENERATOR to reach it.

Why it exists: CHAOS assigns kick, snare and hat roles from the 120 Hz, 250-4k and 7k bands, so a kubyz break comes out
almost all "kick" (TATAR 101: 16 of 16; the reed's C#2 drones under every slice). The phrase of a kubyz break is its
vowel moving through the bar (i i i a a a u u u), and slices chosen per 16th chop it.

How it works, on each beat:
- **SPAN** %: the beat may start a LONG piece. The loop's own slice plays on through the following ones with no
  retrigger and no GATE, for up to **LENGTH** (a beat, half a bar or a bar; 50/35/15 % among the allowed lengths).
- **SPACE** %: the beat may REST, fading over 30 ms.
- **VOWEL** %: the GENERATOR's swaps pick a slice with the same vowel. `brk_auto_roles` ranks each slice's 900-4000 Hz
  against 250-900 Hz energy into thirds, stored in roles bits 4-5.

PRESETS on the page picks a style:

| Style | SPAN | LENGTH | SPACE | VOWEL |
|---|---|---|---|---|
| RAVE | off | | | |
| HOUSE | 35 | half a bar | 10 | 70 |
| DEEP | 50 | half a bar | 25 | 100 |
| AMBIENT | 75 | a bar | 35 | 100 |

Agent control: `ED_X 8 op 7` (fm1-lab `tools/kz.py ambient` / `kz.py span 60`). Settings live in `set2.kz` (taken from
`rsv`, so older saves read as off).

Measured on the FM-1 (P1 + BASHKIR 134, 20 s each, BREAK stem):

| | Attacks | Longest stretch without one | Quiet |
|---|---|---|---|
| RAVE | 4.4/s | 345 ms | 2 % |
| AMBIENT | 2.4/s | 1370 ms | 13 % |

Neither take had holds.

The image is exactly at the app slot (581,564 B): the next feature needs room first. Candidates: the splash (12.7 KB)
into the flash data area, or one break fewer.

### Why 4 channels, not 8
Memory, not CPU. The deep ring lives in the pool: 768 frames x 2 B x channels (6 KB at 4 ch). The build insists on
>= 3072 B of pool headroom (`pool_spare`), now ~3.6 KB.
- 6 ch needs ~3 KB more: move UI buffers (e.g. `kv_rgb_n`/`kv_px_n`/`kv_wave_n` in ui/kick.c, 1.4 KB) to RAM.
- 8 ch needs ~6 KB more: does not fit.
- Already moved out of the pool for the deep ring: `kp`, `pp`, `rm_a`, `wave_b`, `scope`, `demo_sky`, `ovl_line`.
- RAM .data+.bss 93,160 of 98,304 B. Image ~575.5 KB of 581,564 (APP_SLOT 0x8DFBC).
- 2 data-cache ways run as RAM (`cache_ram_ways = 2`, `BRK_CRAM`, guarded by `brk_cram_ok`).
- No `memmove` on the device (link error): shift arrays by hand.

## Markers for a recorder
With CLOCK OUT on, over USB only, while playing (`app_loop`, end):
- the pattern now playing: program change on channel 16, 0..63 (sent again at every start);
- a drop: CC 102 on channel 16, its count mod 128;
- the break playing: CC 103 on channel 16, its index (again at every start; kubyz12);
- every bar's downbeat: CC 104 on channel 16, the bar number mod 128 (kubyz12b), so a recorder that starts mid-play
  still finds the grid;
- the kick memory now: CC 105, 0..19 (kubyz12c), a REAPER take marker "KICK n" on the DRUMS item;
- the slice sounding: CC 106, slice + 1, 0 none (kubyz12c; not drawn yet);
- the break's loop start, every 32 steps: CC 107, its count mod 128 (kubyz12c): Catch cuts every track into one item
  per cycle, named "P38 DISCO · BASHKIR 122" and coloured by the pattern.

- the drums as they play (kubyz12e): GM notes on channel 15, 36 kick, 38 snare, 42 hat (46 open), 39 clap, after
  CHANCE, NUDGE, HITS, rolls and KIL; each queued by the render with its sample's time and sent by the 1 kHz tick (as
  the clock ticks), note off 20 ms later. Catch puts each on its nearest clock tick and writes a PATTERN folder of
  MIDI tracks (KICK, SNARE, HAT, CLAP) into the .rpp. Pads played by hand are not sent yet.

- kubyz12f, the grid on the FM-1's own samples: on every downbeat (from the render, at its sample's time) CC 104 and
  a stamp, SysEx `F0 7D 43 48 30 bar_lo bar_hi s0..s4 F7`, the render's sample count at that downbeat (since power-on,
  7 bits a byte, mod 2^32). The pattern (PC), the break (CC 103, when it is swapped in, not when picked) and the drop
  (CC 102) go out on the downbeat they come in at, with the stamp. The main loop only sends the loop (CC 107), the
  slice (CC 106) and the kick memory (CC 105). Catch fits the stamps' arrival to their sample counts: the audio is
  those samples, so the bars, the tempo (exact: 140.0, not the 140.1 the Mac's clock read) and every event land on
  the audio with no snapping and no drift (the FM-1's crystal runs 0.07 % off the Mac's).

One message per `app_loop` pass, between screen draws: a marker arrives up to ±70 ms off the bar it means (take
23.30.56: loops at bars 6.010, 8.032, the pattern change 68 ms early). The audio itself follows the clock exactly, so
Catch snaps loop cuts and pattern / break / drop markers within 0.2 bar of a bar line onto it (steady tempo only); a
kick change stays where it came. A break switched by hand mid-bar (12.23) is more than 0.2 bar off and stays.

The CONTROLLER protocol uses channel 16 notes, CCs 16.. and 127, never these. FM1 Catch turns them into REAPER
markers (P5, DROP, "BRK TATAR 105" in teal) and takes bar 1 from MIDI START, else the first CC 104, else the first
pattern change; never from a break change (it is not on a bar line: take 23.12.15 came out off the grid that way).
Measured (fm1-lab `tools/gridcheck.py`, take 23.19.29): kicks land +12.6 ms after the grid lines, the USB path.

## The hand counter (kubyz12, 29 Nov 2026)
`ui/main.c` `hand_n`: +1 per key or button going down, +1 per encoder turn in `input()`. STATUS (`ED_X 1`) carries
it as two bytes AFTER the scope columns (offset 32 + 4 x columns, little end), so the Studio's reading is unchanged;
the STATUS reply buffer grew to 34 + 240 x 4. fm1-lab's jam reads it: any change = the player is playing, hands off.

## Mix defaults
- Kick volume 0.6 (was 0.8): the stems measured KICK -19.3 vs BREAK -23.4 LUFS (+4.1 LU); now about +1.5.
- DUCK 30 by default (MASTER page K3; DYNAMICS K3 release, K4 BREAK/PERC/BOTH).
- DUCK used to hear only the sequencer's kicks: pad and MIDI kicks (`kick_hit`) bypassed `ka[]`. `kick_hit_due()`
  now puts them at the block's start.
- A device's saved settings override these defaults.

## STEREO
A side-only widener (`wide()`: 7 ms ring, HP 300 Hz, `WIDE_G` 0.35, l += s, r -= s): mono-compatible.

## Build notes
- Engine tests: `CC=<wrapper adding -Wno-float-conversion> sh tests/engine/run.sh OUT` (kick.c, upstream, newer
  clang). 248/248.
- Host simulator: `./.py-raqm base/tools/build.py --host app` (system python3 lacks libraqm); `usbwav FILE` in a host
  script records all USB channels (FILE relative to the output dir).

## Patterns, names, SAVE, DROP over SysEx (kubyz9-11, 29 Nov 2026)
- P9-P64 were filled from fm1-lab `tools/fill_patterns.py` (drums over 2 bars; break chops in 22 of them). PRESETS
  says the pattern's rhythm: `app/pat_names.h`, generated by `fill_patterns.py --names` (P1-8: no name).
- SAVE while playing: STOP, the flash write, PLAY again (a write stalls the sound; the clock's stop/start lets a
  recorder split the take there).
- `ED_X 8 {8, 5, v lo, v hi}`: DROP into pattern v (0..63; 0xFFFF as SEL x3), while playing (`build_click_to`).
- Every Studio edit applies to the pattern open now: a script writing while someone turns PRESETS writes the wrong
  pattern. fm1-lab's tools check the pattern in each reply and stop.

### kubyz12g: drum notes carry their place in the bar (30 Nov 2026)
USB MIDI from the FM-1 arrives in bursts when the main loop stalls: on take 00.21.56 (12f) 45 of 451 drum notes were
9..53 ms off their 16th, and a host-time fit over the stamps put a program change 36 ms before its bar. So:
- a drum note's velocity is its place in its bar, 1..96 (1/96 bar = a 1/24 quarter), counted from the last downbeat's
  sample (`rk_tick`); a note just before the block's downbeat counts back from it (a high place, the bar before);
- FM1 Catch takes the bar from the stamps (the last one before the note arrived, or the one before when a high place
  arrives in the first quarter of the next bar) and the place from the velocity: no arrival time in it;
- pattern, break, drop and loop markers go to the bar of the nearest stamp in arrival time (they ride the same queue
  or come within ~20 ms of it), one LOOP per bar.

## kubyz12o: KUBYZ modes on K1, patterns back on PRESETS (30 Nov 2026)
12m put the four styles on PRESETS, which took the pattern away on that page. Now PRESETS picks the pattern as on
every HOME page, and K1 is the MODE: a whole recipe of SPAN, LENGTH, SPACE, VOWEL (`KZ_MODE_V` in `ui/main.c`):

| Mode | SPAN | LENGTH | SPACE | VOWEL |
|---|---|---|---|---|
| RAVE (as before KUBYZ) | 0 | - | 0 | 0 |
| TIGHT | 25 | 1/8 | 0 | 40 |
| BOUNCE | 40 | beat | 5 | 60 |
| GARAGE | 50 | beat | 15 | 80 |
| HOUSE | 35 | 1/2 bar | 10 | 70 |
| DEEP | 50 | 1/2 bar | 25 | 100 |
| DUB | 45 | 1/2 bar | 40 | 100 |
| PHRASE | 70 | 1/2 bar | 10 | 100 |
| BREATH | 60 | bar | 30 | 100 |
| AMBIENT | 75 | bar | 35 | 100 |
| DRIFT | 90 | bar | 50 | 100 |
| SPARSE | 30 | beat | 60 | 100 |
| WHOLE | 100 | bar | 0 | 100 |

K2-K4 bend the mode's SPAN, LENGTH, SPACE. The mode is kept in `set2.kz[4]` (rsv 22 -> 21; an older save reads 0,
RAVE). Agent: `ED_X 8 op 7`, what 4 = the mode's index (fm1-lab `tools/kz.py dub`).

Room: the start screen's LOAF BREAKER lettering (`title_data.h`, 6 KB) is drawn with the font now (`CH_TITLE_ART 0`;
the splash keeps its picture). Image 575,096 of 581,564 B (6.4 KB free, was 48 B).

## kubyz12p: kick styles for the kubyz (ARP › ASSIGN, 30 Nov 2026)
ARP › ASSIGN's PRESETS gives SEL + K1..K4 four knob functions at once; LOAF's styles are all hardcore (TERROR ..
FLEXOR). Three more after FLEXOR (`KSTYLE` in `ui/track.c`), the break first:

| Style | SEL+K1 | SEL+K2 | SEL+K3 | SEL+K4 |
|---|---|---|---|---|
| KUBYZ | BRK FLT | GATE | DECAY (sub) | DRUM FLT |
| KUBYZ DEEP | BRK FLT | CLEAN SUB | DECAY | GLIDE |
| KUBYZ DUB | BRK FLT | GATE | REV BASS | DECAY |

GATE on a knob: how long each slice rings, live (it was 95 % and read as "the breaks are too short").

## kubyz12q: the screen follows a KUBYZ piece (30 Nov 2026)
A long KUBYZ piece is one trigger that runs on through the next slices, so `status.slice` (the keys' lights, the
playhead redraw, Catch's slice marker CC 106) stayed on the slice it began on: "P4 shows 9 9 9 10 10 10, the screen
does not move". The voice now carries `kz` (set in `kz_step`, cleared by `trigger`) and, for such a voice only, the
status reports the slice under the playhead. Only KUBYZ: a key loop and the split halves keep the started slice
(three engine tests read it that way).

## 12t: no LOAF LORD left (30 Nov 2026)
The update screen (app/loader/ldr_loaf.h, felucca-bsp's loader with LOAF's picture) showed LOAF BREAKER's face and lettering
while an update was written: now the kubyz icon (tools/make_egg.py art/kubyz_icon.png --name LDR_LOAF --fit 129x129
--smooth, 5,043 B instead of 6,907: the package 619,411 B). SCREEN FX's eighth, LOAF LORD (32 x 32 faces falling), is
KUBYZ: the same rain with the icon (ui/common.c LOAF_PX regenerated, 512 B as before). README opens with a table of what
differs from LOAF BREAKER; fmhub.json's `what` says it too.

## 12u: the author's 64 patterns as the factory ones (30 Nov 2026)
Patterns live in the saves, not the firmware: anyone installing it got 64 empty ones (under pat_names.h's names).
Now `app/factory_pats.h` holds the 64 from a backup of the author's FM-1 (`tools/make_factory_pats.py BACKUP app/factory_pats.h`:
per group OBJ_PG0/KG0/SG0 + g and its part of OBJ_DX, each LZSS-packed on its own, 22,912 B as 3,836 B; `fp_unpack` in
app.c, checked byte for byte against the backup). A group with no objects of its own (a new FM-1, RESET ALL, an older
save's groups past P16) comes in as `grp_factory(g)`; a saved group never changes. Image 579,548 B of 581,564 (~2 KB
left). Scenario factorypats (a new FM-1: P2's kick and hat lanes). To refresh them: back up the FM-1
(`fm1_backup.py backup F --magic LBRK`), run the tool, build.

## 12v: the sound pack's own licence (30 Nov 2026)

The kubyz recordings leave CC BY 4.0 for `breaks/LICENSE.md` (KUBYZ BREAKER Sound License 1.0): free in anyone's
music, commercial included, with credit; not resold as a pack; never registered with Content ID or another
fingerprint system. Why: the author releases his own tracks built on these sounds through a distributor with Content
ID; under CC BY anyone could register a track made of them and claim his uploads (and CC BY forbids no such thing).
Copies from v1.0.0-1.0.2 stay CC BY (a CC licence can't be taken back). The release zip carries LICENSE.md instead
of the one-line LICENSE.txt.

## The drums' look-ahead limiter (kubyz12r/12s, 30 Nov 2026)
"Треск, перегруз на бочках": the DRUMS stem clipped on 14-16 % of hits (07, 08), always with a snare in them. The
snare's crack is its first 2 ms, ~9 dB over its body; at +12 dB over internal full scale it slammed the master's
one-sample limiter. 12r put a 0.5 ms-attack limiter on `perc[]` (snare, hat, clap; not the kick): too slow, lone
snares still -3 dBFS on the stem. 12s looks ahead `PERC_LA` 64 samples (drums 1.45 ms late, 256 B of pool), ceiling
`PERC_CEIL` 1.4 (-9 dBFS on the stem, a loud kick's peak), release ~55 ms. Same tracks re-recorded by demo_album.py:
stem clip runs 132 -> 0 (07), 73 -> 0 (08), kick level unchanged. Measure: scratchpad-style `takecmp.py` /
`clipwho.py` (clip runs on stems.wav ch 4, which notes sit under each clip).

# Where every sound in KUBYZ BREAKER comes from

Every recording in this repository and in the sound pack is the author's (fortunto2) own kubyz playing, recorded by
him. They are licensed under the [KUBYZ BREAKER Sound License](LICENSE.md): free in your own music, commercial
included, with credit "kubyz recordings by RUST"; not for resale as a pack, not for Content ID. Copies from
v1.0.0-1.0.2 stay CC BY 4.0.

| Folder | What | Origin |
|---|---|---|
| `kubyz_raw/` | the takes as cut, untuned | own recordings: Tatar (`kubiz-tatar-*`) and Yakut (`yakut-*`) kubyz phrases; 2-bar cuts of the author's own kubyz beats (`*_bpm_2bars`) |
| `kubyz/` | the same, tuned to C# -10 cents at 120 BPM (`TUNING.json`: each file's shift in semitones) | `tools/tune_kubyz.py` from `kubyz_raw/` |
| `kubyz_user/` | breaks for the FM-1's user area (sent from the Breaks page) | own recordings: Bashkir (`bash_*`) and Tatar kubyz, see its README |

None of these were sampled from records or from sample packs.

The drums (kick, snare, hat, clap) are synthesized by the firmware. They are not samples.

LOAF BREAKER, which this firmware comes from, also carries breaks sampled from records and Cyberworm's Amen loops.
None of them are in this repository or in its releases.

# YOU BEAUTY JO · 3rd Anniversary Campaign

Production package for the 3rd anniversary Instagram Reel, Story teaser, cover and logo reveal.

Start with [`PRODUCTION-BIBLE.md`](PRODUCTION-BIBLE.md). It holds the concept, voice-over script, frame-by-frame timeline, on-screen text, audio plan, asset list, editing steps and the QC report. The CapCut steps are in [`CAPCUT-GUIDE.md`](CAPCUT-GUIDE.md) (Arabic).

## Status: v2, the 4-year reel (current direction)

The client changed the brief: the brand turns **4**, the reel follows the song they chose ("Original audio" with JD Habibi, 20 s), and the client adds that song inside Instagram. The v2 reel is 42 beats long (20.16 s at the placeholder 125 BPM) and carries no audio of its own.

| Beats | Section | On screen |
|---|---|---|
| 0-4 | Hook | Rose-gold 4 over the copper straightener, "Years of Beauty", "4 سنين من YOU BEAUTY" |
| 4-8 | Family | Counter to 50,000 over four hair results, "قدرنا نبني عيلة من" |
| 8-14 | Goal and trust | "كان هدفنا منتجات للشعر، مختارة بعناية… وبجودة عالية", then "وهمّنا الوحيد نكسب ثقتكم" |
| 14-24 | Celebrities | Each one holding the device, then her hair result |
| 24-32 | Products | One product shot per beat |
| 32-36 | Thank you | "شكراً للي اشترى منّا، وللي وثق فينا، وللي بحب YOU BEAUTY" |
| 36-42 | End card | Logo seal, "ودايماً، إن شاء الله، عند حسن ظنكم", "4 Years of Beauty" |

- Tempo is a placeholder until the song is measured. Run `python3 source/beat_sync.py <song> <start>`, then rebuild with `python3 source/build_v2.py <footage> <work> <out.mp4> <bpm> <first_downbeat>`.
- The word "Dyson" (دايسون) must not appear. V03 (mirrored box that prints it) and the V11 box shots that show it are not used.
- V09 was filmed with a mirrored front camera. The build flips it back ("unmirror") so its device text reads correctly.
- After a footage-only change, add `--reuse-gfx` to skip the graphics render.
- The 50,000 figure comes from the client ("تقريبا 50,000"). Confirm it before publishing.

## Status of v1 (3rd anniversary brief, replaced by v2)

The v1 reel and story are cut from the 12 supplied brand videos. They carry the graphics, the brand's own logo and a sound-effects bed. They still need the recorded voice-over and a licensed music track.

## Files

| Path | What it is |
|---|---|
| `exports/video/YOUBEAUTY_4Y_Reel_v2_draft.mp4` | **v2 reel draft**, 20 s, 4-year direction, silent (the song is added in Instagram) |
| `exports/video/YOUBEAUTY_3Y_Reel_v1_SFX-only.mp4` | **v1 reel**, 44 s, real footage, sound effects only (no music, no VO) |
| `exports/video/YOUBEAUTY_3Y_Story-Teaser_v1.mp4` | **v1 Story teaser**, 15 s |
| `exports/video/03_logo-reveal-3s_FINAL.mp4` | 3 s logo reveal with the brand's logo seal |
| `exports/stills/06_reel-cover_FINAL.png` | Reel cover with the logo seal |
| `exports/stills/07_color-palette.png` | Approved colour board (source: `source/palette.html`) |
| `exports/video/04_hook-0-3s_PLATE.mp4` | Opening graphics (0 to 3 s) |
| `exports/video/05_finale-35-44s_PLATE-no-logo.mp4` | Closing graphics (34.8 to 44 s) without the logo |
| `exports/video/*_ANIMATIC-guide.mp4` | First-pass animatics with coded shot slots (timing reference only) |
| `exports/text-overlays/` | Every on-screen line as a transparent 1080x1920 PNG, already in position |
| `exports/subtitles_ar.srt` | Arabic subtitles timed to the VO |
| `capcut-package/` | CapCut kit: graded clips in order, plates, text PNGs, scrims, logo seal, reply card, SFX, subtitles, timeline CSV |
| `source/engine.html` | Motion engine. All timing and text live in its `CFG` object |
| `source/render.js` | Frame-by-frame renderer (Playwright + ffmpeg) |
| `source/assets.html` | Builds the logo seal and the reply card from crops of the supplied videos |
| `source/build_final.py` | Cuts, grades and assembles the v1 reel and story from the footage |
| `source/build_capcut.py` | Builds `capcut-package/` from the same shot list |
| `source/engine4.html` | v2 graphics layer. Every timing is in beats of the song |
| `source/build_v2.py` | Cuts the v2 reel on the beat grid and lays the graphics and logo seal on top |
| `source/beat_sync.py` | Measures a song's tempo and beats so the cuts land on them |

## Rules this package keeps

- No product, logo, customer message or person is AI-generated. Every picture comes from the supplied videos.
- The logo is a crop of the brand's own outro (V11), unchanged in shape and colour.
- No prices, discounts or purchase calls. V06 is excluded because a price is on every frame; the price line in V07 is cropped out.
- Raw footage is not committed. Keep it outside the repo.

## Re-render

Needs Node, Playwright with Chromium, ffmpeg and Python 3 with Pillow.

```bash
cd source
W=/path/to/work; F=/path/to/footage   # F holds the clips renamed V01..V12 (see FOOTAGE in build_final.py)
node render.js alpha reel $W/gfx_reel.mov 3.0 35.5
node render.js alpha story $W/as.mov 2.4 11.2
node render.js asset medallion $W/medallion.png
node render.js asset reply $W/reply.png
node render.js video story 0 $W/story_hook.mp4 0 2.9
node render.js video story 0 $W/story_end.mp4 10.6 15
python3 build_final.py $F $W ../exports
python3 build_capcut.py $F $W ../exports ../capcut-package
```

Fonts: Alexandria and Cormorant Garamond (SIL Open Font License), bundled in `source/fonts/`.

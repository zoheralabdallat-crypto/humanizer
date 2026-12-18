# YOU BEAUTY JO · 3rd Anniversary Campaign

Production package for the 3rd anniversary Instagram Reel, Story teaser, cover and logo reveal.

Start with [`PRODUCTION-BIBLE.md`](PRODUCTION-BIBLE.md). It holds the concept, voice-over script, frame-by-frame timeline, on-screen text, audio plan, asset list, editing steps and the QC report. The CapCut steps are in [`CAPCUT-GUIDE.md`](CAPCUT-GUIDE.md) (Arabic).

## Status: v6, the 4-year script video (current direction)

The client sent a full script and asked for: no song, no opening hook, the whole script on screen from the first line to the last, mostly product shots, and up to 50 s. The video is 49.8 s, 1080x1920, 30 fps.

v6 is the quality master. It fixes three faults found by measuring v5:

- **Text size.** `fit()` in `engine5.html` measured every line as 1080 px wide, so every line came out at 78% of its set size. Lines now render at their set size; only lines wider than 840 px shrink. The order button text is 76 px, not 59.
- **Brand colour.** The graphics and logo seal were converted to video colour with the BT.601 matrix, while players read HD video as BT.709. The brand pink #E2577E (226,87,126) showed as (234,101,123). It now measures about (224,87,125), and the file is tagged BT.709.
- **Picture.** The clips are 720x1280. Each shot now gets a light denoise, one Lanczos resample to its push-in size instead of two, and contrast adaptive sharpening instead of unsharp. The delivery file is the master encode (CRF 15), not a second encode. No AI upscaling touches the products, so no logo or product detail can change.

The fonts and the full on-screen text, with every line's timing, size and colour, are in `exports/text-and-fonts/`.

v5 polished v4:

- The text is 15% larger and appears word by word. Each highlighted word pops once it lands.
- Two shots without a product are replaced with product shots (the ENZO dryer and the pink hot air brush).
- A quiet sound design: soft whooshes on each sentence, a shimmer and low hit on the 49 counter, confetti, a chime on "thank you" and a riser into the end card. Every sound is synthesized here. There is no music, so nothing needs a license.
- The order button on the end card is larger (76 px text), breathes, and a light sweeps across it.
- Two files: `..._49s.mp4` with the sound design, and `..._49s_silent.mp4` for when music is added in Instagram.
- A 15 s Story cut (`..._v6_Story-15s.mp4` in v6). A Story lives for 24 hours, like the gift, so it carries the offer: the reel's first 11.6 s (the idea, 49 thousand, 4 years, the gift), then the end card. Add an Instagram link sticker to WhatsApp under the end card text (about y 1480-1600); the bottom 340 px stay free for the reply bar.

| Seconds | Script | Pictures |
|---|---|---|
| 0-1.8 | "كانت مجرد فكرة…" | Copper straightener, close up |
| 1.8-4.4 | "واليوم صارت عيلة من 49 ألف!" (counter to 49) | Three customers, three products |
| 4.4-11.6 | 4 years since YOU BEAUTY JO launched, the celebration, the 24-hour gift | The YOU BEAUTY bag, a hot air brush, the gift bag |
| 11.6-15.8 | "أربع سنين من الجمال… من الثقة… من النجاح" | Curling wand, multi-styler, hot air brush |
| 15.8-21.5 | Products chosen with care, quality, fair prices, a real warranty | Straightener, styler set, dryer |
| 21.5-29.9 | Every girl who trusted us, thank you, your trust, we will grow | Customers with the products |
| 29.9-42.8 | Our promise, our achievement, real beauty, "كوني إنتِ…" | Products and hair results |
| 42.8-46.9 | "JUST BE YOU." "جمالك ينبع من داخلك." "صبايا، احتفلوا معنا…" | Hair results, confetti |
| 46.9-49.8 | "اطلبي هسّا… الهدية لمدة 24 ساعة فقط!" | Blush end card with the logo seal |

- Story build: `python3 source/build_story.py <footage> <work> <out.mp4>`. It reuses the reel's shots, cards and sounds (`engine5.html?cut=story`), so a change to the reel's first 11.6 s or its end card carries over.
- Build: `python3 source/build_v4.py <footage> <work> <out.mp4>`. It writes `<out.mp4>` with sound and `<out>_silent.mp4`. The sound cues live in `CUES` in `source/build_v4.py`. The text and timing live in `CARDS` in `source/engine5.html`; the shots live in `SHOTS` in `source/build_v4.py`. Keep the two in step. After a graphics-only change, add `--reuse-foot` to skip the footage cut; after a footage-only change, `--reuse-gfx` skips the graphics render.
- V05, V09 and V12 were filmed with a mirrored camera (the bag and device text read backwards). The build flips them back. V12's Instagram watermark then reads backwards, so a patch of plain wall hides it on the bag shot only.
- Not used: V05 after 5.1 s (the box has a "دايسون Original" sticker), V11 before 8.2 s or between 10.0 and 12.5 s (box text), V09 after 7.0 s in its horizontal shot (6.03-8.87 s: the device end prints the excluded name upside down from about 7.1 s), V03, V06, V07.
- Every frame that shows a device or packaging was checked zoomed in, upright and upside down. The only printed text left is ENZO, "AIR R"/"AIR L" and the regulatory label (CE, "ENZO HOT AIR STYLER").
- The script adds a 24-hour gift and "اطلبي هسّا". The first brief ruled out purchase calls; the client asked for these lines in the new script. Confirm the gift offer and the 49,000 figure before publishing.

## Status of v2, the 4-year reel on the song (replaced by v4)

The client changed the brief: the brand turns **4**, the reel follows the song they chose ("Original audio" with JD Habibi, 20 s), and the client adds that song inside Instagram, starting at 0:00. The song was measured at 93.55 BPM with its first beat at 0.441 s. The reel is 30.4 beats long (19.95 s) and carries no audio of its own.

| Beats | Song | Section | On screen |
|---|---|---|---|
| 0-4 | Intro | Hook | Rose-gold 4 over the copper straightener, "سنين من الجمال", "مع YOU BEAUTY" |
| 4-8 | First groove | Family | Counter to 50,000 over four hair results, "قدرنا نبني عيلة من" |
| 8-13 | First groove | Goal and trust | "كان هدفنا منتجات للشعر، مختارة بعناية… وبجودة عالية", then "وهمّنا الوحيد نكسب ثقتكم" |
| 13-17 | First groove | Thank you | "شكراً للي اشترى منّا، وللي وثق فينا، وللي بحب YOU BEAUTY", one line per beat |
| 17-20 | Break | Celebrities | One celebrity holding the device, "مشاهير جرّبوا منتجاتنا" |
| 20-24 | Second groove | Results | Hair results, cut on the beat and the off-beat accents |
| 24-28 | Second groove | Products | Product shots, "اخترناها إلكم بعناية" |
| 28-30.4 | Second break | End card | Logo seal, "ودايماً، إن شاء الله، عند حسن ظنكم", "4 سنين من الجمال" |

- To use another song, run `source/make_final_v2.sh <song> <footage> <work> <out.mp4>`. It measures the song with `beat_sync.py` and rebuilds. Section lengths are set for this song's breaks, so check them for a new song.
- The word "Dyson" (دايسون) must not appear. V03 (mirrored box that prints it) and the V11 box shots that show it are not used.
- V09 was filmed with a mirrored front camera. The build flips it back ("unmirror") so its device text reads correctly.
- After a footage-only change, add `--reuse-gfx` to skip the graphics render.
- The 50,000 figure comes from the client ("تقريبا 50,000"). Confirm it before publishing.

## Status of v1 (3rd anniversary brief, replaced by v2)

The v1 reel and story are cut from the 12 supplied brand videos. They carry the graphics, the brand's own logo and a sound-effects bed. They still need the recorded voice-over and a licensed music track.

## Files

| Path | What it is |
|---|---|
| `exports/video/YOUBEAUTY_4Y_Script-Video_v6_49s.mp4` | **4-year script video v6 (deliver this)**, 49.8 s, the full script word by word over product footage, quiet sound design, no song |
| `exports/video/YOUBEAUTY_4Y_Script-Video_v6_49s_silent.mp4` | The same video with a silent track, for adding music in Instagram |
| `exports/video/YOUBEAUTY_4Y_Script-Video_v6_cover.jpg` | Reel cover, 1080x1920, taken from the video |
| `exports/video/YOUBEAUTY_4Y_Script-Video_v6_Story-15s.mp4` | 15 s Story cut with sound: the opening, the 24-hour gift and the end card |
| `exports/video/YOUBEAUTY_4Y_Script-Video_v6_Story-15s_silent.mp4` | The same Story with a silent track |
| `exports/text-and-fonts/` | The fonts (SIL OFL, with licenses), every on-screen line with timing, size and colour, an SRT for CapCut and a plain text copy |
| `exports/video/YOUBEAUTY_4Y_Script-Video_49s_silent.mp4` | v4 of the script video (replaced by v6) |
| `exports/video/YOUBEAUTY_4Y_Reel_FINAL_silent.mp4` | v2 4-year reel, 19.9 s, cut on the song, silent (the song is added in Instagram from 0:00) |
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
| `source/engine5.html` | Script video graphics layer: the script cards (word by word), the 49 counter, confetti and the end card. Timings are in seconds |
| `source/build_v4.py` | Cuts the script video's product footage, lays the graphics and logo seal on top, and adds the sound design |
| `source/build_story.py` | Builds the 15 s Story cut from the same shots, cards and sounds |

## Rules this package keeps

- No product, logo, customer message or person is AI-generated. Every picture comes from the supplied videos.
- The logo is a crop of the brand's own outro (V11), unchanged in shape and colour.
- No prices or discounts. V06 is excluded because a price is on every frame; the price line in V07 is cropped out. The v4 purchase call and gift come from the client's own script.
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

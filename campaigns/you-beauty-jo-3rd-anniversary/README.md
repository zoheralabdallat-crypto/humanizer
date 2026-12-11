# YOU BEAUTY JO · 3rd Anniversary Campaign

Production package for the 3rd anniversary Instagram Reel, Story teaser, cover and logo reveal.

Start with [`PRODUCTION-BIBLE.md`](PRODUCTION-BIBLE.md). It holds the concept, voice-over script, frame-by-frame timeline, on-screen text, audio plan, asset list, editing steps and the QC report.

## Files

| Path | What it is |
|---|---|
| `exports/video/01_reel-44s_ANIMATIC-guide.mp4` | Full 44 s reel at final timing, with coded shot slots and a VO strip |
| `exports/video/02_story-teaser-15s_ANIMATIC-guide.mp4` | 15 s Story teaser |
| `exports/video/03_logo-reveal-3s_PLATE-no-logo.mp4` | Final 3 s logo reveal; the logo space is empty and lit |
| `exports/video/03_logo-reveal-3s_ANIMATIC-guide.mp4` | Same reveal with the logo slot marked |
| `exports/video/04_hook-0-3s_PLATE.mp4` | Final opening graphics (0 to 3.3 s) |
| `exports/video/05_finale-35-44s_PLATE-no-logo.mp4` | Final closing graphics (34.8 to 44 s), waiting for the logo |
| `exports/stills/` | Reel cover (clean and guide) and safe-zone checks |
| `exports/text-overlays/` | Every on-screen line as a transparent 1080x1920 PNG, already in position |
| `exports/subtitles_ar.srt` | Arabic subtitles timed to the VO |
| `source/engine.html` | Motion engine. All timing and text live in its `CFG` object |
| `source/render.js` | Frame-by-frame renderer (Playwright + ffmpeg) |

## Rules this package keeps

- No product, logo, customer message or person is AI-generated. Slots wait for real material.
- The original logo is never drawn. Every logo position is an empty, lit space.
- No prices, discounts or purchase calls.

## Re-render

Needs Node, Playwright with Chromium, and ffmpeg.

```bash
cd source
npm i playwright   # only if it is not installed
node render.js video reel 1 ../exports/video/01_reel-44s_ANIMATIC-guide.mp4
node render.js still cover 0 ../exports/stills/06_reel-cover_CLEAN.png 0
node render.js overlay s03_ar ../exports/text-overlays/s03_ar.png
```

Fonts: Alexandria and Cormorant Garamond (SIL Open Font License), bundled in `source/fonts/`.

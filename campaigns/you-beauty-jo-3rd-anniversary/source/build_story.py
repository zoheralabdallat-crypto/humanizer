#!/usr/bin/env python3
"""Assemble the 15 s Instagram Story cut of the YOU BEAUTY JO 4-year script video.

Usage:
  python3 build_story.py <footage_dir> <work_dir> <out.mp4> [--reuse-gfx]

The Story plays the reel's first 11.6 s (the idea, the 49 thousand family, 4 years, the 24-hour gift),
then cuts to the reel's end card: the logo seal, "order now" and "the gift is for 24 hours only".
A Story lives for 24 hours, the same as the gift. Leave room under the end card text for a link sticker.
Every shot, line and sound comes from the reel (build_v4.py, engine5.html ?cut=story). Nothing new is generated.
Like the reel, two files come out: <out.mp4> with sound and <out>_silent.mp4.
<work_dir> must hold medallion.png (render.js asset medallion).
"""
import os, sys

import build_final as bf
import build_v4 as b4

TOTAL = 15.0                 # STORY_DUR in engine5.html
JUMP = 11.6                  # story time of the cut to the end card (JUMP in engine5.html)
SKIP = 46.9 - JUMP           # reel END minus JUMP: reel time = story time + SKIP after the cut
LOGO = b4.LOGO - SKIP        # the seal fades in 0.2 s after the cut, as in the reel

# The reel's first 11.6 s shot for shot, then the reel's footage under the blush end card.
# The blush covers the picture within 0.45 s, so the frozen tail never shows.
SHOTS = [s for s in b4.SHOTS[:8]] + [('V04', 3.65, 2.0, 'v04_nobanner', .05)]
assert abs(sum(s[2] for s in b4.SHOTS[:8]) - JUMP) < 1e-6, 'the first 8 reel shots must end at JUMP'

# The reel's sounds before the cut, a quiet riser into it, and the reel's end-card sounds moved to the cut.
CUES = ([c for c in b4.CUES if c[0] < JUMP] + [(9.80, 'riser', -14)]
        + [(round(t - SKIP, 2), n, g) for t, n, g in b4.CUES if t >= 46.9])


def main():
    src, work, out = [a for a in sys.argv[1:] if not a.startswith('--')][:3]
    here = os.path.dirname(os.path.abspath(__file__))
    b4.SHOTS, b4.TOTAL, b4.LOGO = SHOTS, TOTAL, LOGO   # cut() and compose_audio() read these
    foot = os.path.join(work, 'foot_story.mp4')
    print(f'footage ends at {b4.cut(src, foot):.2f} s')
    gfx = os.path.join(work, 'gfx_story.mov')
    if not ('--reuse-gfx' in sys.argv and os.path.exists(gfx)):
        bf.run(['node', os.path.join(here, 'render.js'), 'alpha5', gfx, f'{TOTAL:.3f}', 'story'])
    med = os.path.join(work, 'medallion.png')
    b4.compose_audio(foot, gfx, med, None, out.replace('.mp4', '_silent.mp4'))
    audio = os.path.join(work, 'sfx_story.wav')
    bf.sfx(work, CUES, TOTAL, audio)
    b4.compose_audio(foot, gfx, med, audio, out)


if __name__ == '__main__':
    main()

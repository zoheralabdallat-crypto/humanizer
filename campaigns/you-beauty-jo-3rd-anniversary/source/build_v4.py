#!/usr/bin/env python3
"""Assemble the YOU BEAUTY JO 4-year script video: the client's full script on screen over product footage.

Usage:
  python3 build_v4.py <footage_dir> <work_dir> <out.mp4> [--reuse-gfx]

No song and no opening hook: the video starts on the first line of the script.
<work_dir> gets the graphics layer (render.js alpha5) and must hold medallion.png (render.js asset medallion).
Every picture comes from the supplied clips. No product, logo or message is generated.
--reuse-gfx keeps <work_dir>/gfx_v4.mov when only the footage changed.
"""
import os, subprocess, sys

import build_final as bf
from build_v2 import GRADE, compose

TOTAL = 49.8   # must match TOTAL in engine5.html
LOGO = 47.1    # the supplied logo seal fades in on the blush end card (END in engine5.html is 46.9)

# Source fixes: bf.CROP plus two flips.
# V05 and V09 were filmed with a mirrored front camera (the bag, box and device text read backwards).
# Flipping them back shows the products as they really are. Neither has burned-in text.
# V12 is mirrored too (its bag reads backwards), but its Instagram watermark and song label were added
# after filming, so after the flip they read backwards; delogo hides that patch of plain wall.
# The patch is only used on the bag shot. In the tray shot her hair crosses it, so that shot stays as posted
# (no text on the set) with only the song label hidden. V12 after 4.0 s is not used: the raised dryer
# passes through the patch and would be smeared.
FIX = dict(bf.CROP, unmirror='hflip', v12_fix='hflip,delogo=x=44:y=296:w=192:h=130')

# (clip, source in, seconds, crop, push-in) in timeline order. Times are checked against each clip's
# own cuts (V02 6.73, V04 6.4-7.3, V05 2.2/5.1/6.73, V09 1.4/2.3/4.5/6.03/8.87/11.27/12.67, V10 4.3, V11 8.2/10.07/12.57/13.97).
# Checked frame by frame: no shot shows the word "Dyson" (Arabic or English), a price, or mirrored product text.
# Not used: V03 (mirrored box that prints "Dyson"), V05 after 5.1 s (box sticker "Dyson Original"),
# V06 (price on every frame), V07 (price line), V11 before 8.2 s or between 10.0 and 12.5 s (box text),
# V09 after 7.0 s in the horizontal shot (6.03-8.87 s): the device end prints "Dyson" upside down from about 7.1 s.
SHOTS = [
    # 0.0  "It was just an idea"
    ('V11', 14.0, 1.80, None, .06),
    # 1.8  "today a family of 49 thousand": three customers with three products
    ('V02', 0.15, 0.87, None, .05), ('V08', 0.0, 0.86, None, .05), ('V04', 12.7, 0.87, 'v04_nobanner', .05),
    # 4.4  "4 years since YOU BEAUTY JO launched": the brand bag, then a product
    ('V12', 0.05, 1.35, 'v12_fix', .05), ('V02', 1.6, 1.35, None, .05),
    # 7.1  "we decided to celebrate"
    ('V05', 0.05, 1.70, 'unmirror', .05),
    # 8.8  "a gift for every girl who orders in the next 24 hours": the YOU BEAUTY bag, no product claimed as the gift
    ('V05', 2.22, 2.80, 'unmirror', .06),
    # 11.6 "4 years of beauty, of trust, of success"
    ('V08', 1.4, 1.20, None, .05), ('V09', 2.32, 1.20, 'unmirror', .05), ('V04', 7.6, 1.80, 'v04_nobanner', .05),
    # 15.8 "products chosen with care"
    ('V11', 12.6, 1.25, None, .06), ('V12', 2.0, 1.15, 'v12_nolabel', .05),  # as posted: no text on the set, her head crosses the patch
    # 18.2 "quality you deserve, fair prices"
    ('V11', 8.25, 1.50, None, .06),  # the clip cuts at 8.2 s; the frames before it show the box edge text
    # 19.7 "a real warranty"
    ('V10', 5.4, 1.80, None, .05),
    # 21.5 "every girl who trusted us"
    ('V02', 5.0, 1.70, None, .05), ('V04', 5.35, 1.10, 'v04_nobanner', .05),
    # 24.3 "from the heart, thank you"
    ('V09', 12.7, 1.70, 'unmirror', .05),
    # 26.0 "your trust is our secret", "we will grow"
    ('V04', 0.3, 1.40, 'v04_nobanner', .05),
    ('V02', 8.0, 1.60, None, .05), ('V09', 6.08, 0.90, 'unmirror', .05),  # must end before 7.0 s (see above)
    # 29.9 "our promise"
    ('V04', 10.9, 1.15, 'v04_nobanner', .05), ('V10', 0.0, 1.15, None, .05),
    # 32.2 "our biggest achievement", "our story has just begun"
    ('V09', 3.55, 0.90, 'unmirror', .05), ('V09', 4.55, 0.90, 'unmirror', .05),
    ('V02', 3.3, 1.60, None, .05),
    # 35.6 "real beauty starts inside", "you don't need to be like anyone"
    ('V01', 5.6, 2.10, None, .05),
    ('V09', 11.35, 0.87, 'unmirror', .05), ('V08', 2.3, 0.87, None, .05), ('V04', 13.6, 0.86, 'v04_nobanner', .05),
    # 40.3 "be you", 42.8 JUST BE YOU
    ('V10', 1.2, 1.45, None, .05), ('V02', 9.65, 1.05, None, .05),
    ('V01', 2.9, 2.20, None, .05),
    # 45.0 "celebrate with us", then under the blush end card
    ('V04', 1.75, 2.45, 'v04_nobanner', .05),
]


def cut(src_dir, out):
    """Trim each shot to its exact frames, push in slowly, grade, then join with hard cuts."""
    cmd, parts, t = ['ffmpeg', '-y', '-loglevel', 'error'], [], 0.0
    for i, (clip, t0, dur, crop, zoom) in enumerate(SHOTS):
        f0, f1 = round(t * 30), round((t + dur) * 30)
        n = f1 - f0
        path = next(os.path.join(src_dir, f) for f in os.listdir(src_dir) if f.startswith(clip + '.'))
        # A shot that runs past the end of its clip would come out short and push every later cut out of place.
        length = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                                      capture_output=True, text=True, check=True).stdout)
        if t0 + n / 30 > length - 0.04:
            sys.exit(f'{clip} at {t0} s needs {n / 30:.2f} s but the clip ends at {length:.2f} s')
        cmd += ['-ss', str(t0), '-t', str(n / 30 + 0.2), '-i', path]
        d = n / 30
        chain = ['setpts=PTS-STARTPTS', 'fps=30', f'trim=end_frame={n}', 'setpts=PTS-STARTPTS']
        if crop:
            chain.append(FIX[crop])
        chain += ['scale=1080:1920:flags=lanczos', 'setsar=1',
                  f"scale=w='2*trunc(540*(1+{zoom}*t/{d:.4f}))':h=-2:eval=frame:flags=bicubic", 'crop=1080:1920',
                  'unsharp=5:5:0.45', GRADE, 'format=yuv420p']
        parts.append(f'[{i}:v]' + ','.join(chain) + f'[s{i}]')
        t += dur
    graph = ';'.join(parts) + ';' + ''.join(f'[s{i}]' for i in range(len(SHOTS)))
    graph += f'concat=n={len(SHOTS)}:v=1:a=0,tpad=stop_mode=clone:stop_duration={TOTAL}[v]'
    bf.run(cmd + ['-filter_complex', graph, '-map', '[v]', '-t', f'{TOTAL:.3f}', '-an',
                  '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', out])
    return t


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    src, work, out = args[:3]
    here = os.path.dirname(os.path.abspath(__file__))
    foot = os.path.join(work, 'foot_v4.mp4')
    print(f'footage ends at {cut(src, foot):.2f} s')
    gfx = os.path.join(work, 'gfx_v4.mov')
    if not ('--reuse-gfx' in sys.argv and os.path.exists(gfx)):
        bf.run(['node', os.path.join(here, 'render.js'), 'alpha5', gfx, f'{TOTAL:.3f}'])
    compose(foot, gfx, os.path.join(work, 'medallion.png'), out, TOTAL, LOGO)


if __name__ == '__main__':
    main()

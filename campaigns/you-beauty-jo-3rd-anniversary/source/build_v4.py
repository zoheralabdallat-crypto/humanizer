#!/usr/bin/env python3
"""Assemble the YOU BEAUTY JO 4-year script video: the client's full script on screen over product footage.

Usage:
  python3 build_v4.py <footage_dir> <work_dir> <out.mp4> [--reuse-gfx] [--reuse-foot]

No song and no opening hook: the video starts on the first line of the script.
Two files come out: <out.mp4> with a quiet sound design made of synthesized effects (no music, nothing licensed),
and <out>_silent.mp4 with a silent track, for when music is added in Instagram.
<work_dir> gets the graphics layer (render.js alpha5) and must hold medallion.png (render.js asset medallion).
Every picture comes from the supplied clips. No product, logo or message is generated.
--reuse-gfx keeps <work_dir>/gfx_v4.mov when only the footage changed; --reuse-foot keeps foot_v4.mp4 when only the graphics changed.
"""
import os, subprocess, sys

import build_final as bf
from build_v2 import GRADE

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
    ('V10', 4.36, 0.95, None, .06), ('V01', 6.45, 1.15, None, .05),   # V10 is not mirrored: its ENZO logo reads correctly
    ('V02', 6.80, 0.87, None, .06), ('V08', 2.3, 0.87, None, .05), ('V04', 13.6, 0.86, 'v04_nobanner', .05),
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
        # The clips are 720x1280 phone reposts. A light denoise first, so sharpening does not lift compression noise;
        # then one Lanczos resample straight to the push-in size (not two), and contrast adaptive sharpening,
        # which adds fewer halos than unsharp. Nothing is invented: no AI upscaling touches the products.
        z = f'(1+{zoom}*t/{d:.4f})'
        chain += ['hqdn3d=1.2:1.2:3:3',
                  f"scale=w='2*trunc(540*{z})':h='2*trunc(960*{z})':eval=frame:flags=lanczos+accurate_rnd+full_chroma_int",
                  'setsar=1', 'crop=1080:1920', 'cas=0.55', GRADE, 'format=yuv420p']
        parts.append(f'[{i}:v]' + ','.join(chain) + f'[s{i}]')
        t += dur
    graph = ';'.join(parts) + ';' + ''.join(f'[s{i}]' for i in range(len(SHOTS)))
    graph += f'concat=n={len(SHOTS)}:v=1:a=0,tpad=stop_mode=clone:stop_duration={TOTAL}[v]'
    bf.run(cmd + ['-filter_complex', graph, '-map', '[v]', '-t', f'{TOTAL:.3f}', '-an',
                  '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', out])
    return t


# Sound design: (seconds, sound, gain in dB). Sounds are synthesized by build_final.sfx. No music.
# Soft whooshes on each new sentence, a shimmer and a low hit when the counter lands on 49,
# confetti on the two celebration lines, a chime on "thank you", and a riser into the end card.
CUES = [(0.02, 'shimmer', -12), (1.70, 'whoosh', -4), (2.15, 'shimmer', -10), (3.20, 'sub', -6), (3.20, 'pop', -6),
        (4.32, 'whoosh', -10), (7.05, 'whoosh', -8), (7.15, 'confetti', -9), (7.62, 'pop', -9),
        (8.70, 'whoosh', -4), (8.95, 'chime', -15), (11.52, 'whoosh', -10), (12.85, 'pop', -14), (14.05, 'pop', -14),
        (15.72, 'whoosh', -11), (18.12, 'whoosh', -12), (19.62, 'whoosh', -11), (21.42, 'whoosh', -12),
        (24.20, 'whoosh', -5), (24.62, 'chime', -11), (25.92, 'whoosh', -12), (27.32, 'whoosh', -12),
        (29.82, 'whoosh', -11), (32.12, 'whoosh', -12), (32.70, 'sub', -12), (33.92, 'whoosh', -12),
        (35.52, 'whoosh', -12), (37.62, 'whoosh', -12), (40.22, 'whoosh', -11), (40.50, 'pop', -12),
        (42.70, 'whoosh', -4), (42.80, 'sub', -7), (42.90, 'shimmer', -9), (44.92, 'whoosh', -9),
        (45.05, 'confetti', -9), (45.10, 'riser', -14), (46.90, 'chime', -7), (46.95, 'confetti', -9), (47.10, 'sub', -9),
        (47.62, 'pop', -6)]


# The graphics and the logo seal are RGB. Convert them to video colour with the BT.709 matrix, the one the footage
# and every HD player use. ffmpeg's default (BT.601) turned the brand pink #E2577E into a lighter salmon.
TO_709 = 'scale=out_color_matrix=bt709:out_range=tv,format=yuva420p'
# Delivery settings: one encode, high quality, colour tagged, so Instagram gets a clean master.
ENCODE = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-profile:v', 'high', '-level:v', '4.2', '-pix_fmt', 'yuv420p',
          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
          '-r', '30', '-movflags', '+faststart']


def compose_audio(foot, gfx, medallion, audio, out):
    """Lay the graphics and the logo seal on the footage. audio=None gives a silent track."""
    graph = (f'[0:v]fps=30,format=yuv420p,setsar=1[f];[1:v]format=rgba,{TO_709}[g];[f][g]overlay=eof_action=pass:format=yuv420[b];'
             f"[2:v]format=rgba,{TO_709},fade=t=in:st={LOGO:.3f}:d=0.5:alpha=1[m];"
             f"[b][m]overlay=enable='gte(t,{LOGO:.3f})':format=yuv420,format=yuv420p[v]")
    sound = ['-i', audio] if audio else ['-f', 'lavfi', '-t', f'{TOTAL:.3f}', '-i', 'anullsrc=r=48000:cl=stereo']
    bf.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', foot, '-i', gfx, '-loop', '1', '-t', f'{TOTAL:.3f}', '-i', medallion,
            *sound, '-filter_complex', graph, '-map', '[v]', '-map', '3:a', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
            '-t', f'{TOTAL:.3f}', *ENCODE, out])


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    src, work, out = args[:3]
    here = os.path.dirname(os.path.abspath(__file__))
    foot = os.path.join(work, 'foot_v4.mp4')
    if not ('--reuse-foot' in sys.argv and os.path.exists(foot)):
        print(f'footage ends at {cut(src, foot):.2f} s')
    gfx = os.path.join(work, 'gfx_v4.mov')
    if not ('--reuse-gfx' in sys.argv and os.path.exists(gfx)):
        bf.run(['node', os.path.join(here, 'render.js'), 'alpha5', gfx, f'{TOTAL:.3f}'])
    med = os.path.join(work, 'medallion.png')
    compose_audio(foot, gfx, med, None, out.replace('.mp4', '_silent.mp4'))
    audio = os.path.join(work, 'sfx_v4.wav')
    bf.sfx(work, CUES, TOTAL, audio)
    compose_audio(foot, gfx, med, audio, out)


if __name__ == '__main__':
    main()

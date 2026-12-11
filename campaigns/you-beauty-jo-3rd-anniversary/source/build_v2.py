#!/usr/bin/env python3
"""Assemble the YOU BEAUTY JO 4-year reel, cut on the beats of the song.

Usage:
  python3 build_v2.py <footage_dir> <work_dir> <out.mp4> [bpm] [first_downbeat_seconds] [--reuse-gfx]

--reuse-gfx keeps <work_dir>/gfx_v2.mov when only the footage changed (same bpm and downbeat).

The song is never mixed in: the client adds it inside Instagram. The tempo and the first
downbeat only place the cuts. The defaults (93.546 BPM, first beat at 0.441 s) were measured
from the song ("Original audio", JD Habibi) with beat_sync.py. The client starts the song at 0:00.

<work_dir> gets the graphics layer (render.js alpha4) and must hold medallion.png (render.js asset medallion).
Every picture comes from the supplied clips. No product, logo or message is generated.
"""
import os, subprocess, sys

import build_final as bf

TOTAL_BEATS = 30.4      # must match TOTAL in engine4.html
LOGO_BEAT = 28.3        # the supplied logo seal fades in here, on the song's second break
# Source fixes: bf.CROP plus "unmirror". V09 was filmed with a mirrored front camera, so its device
# text reads backwards; flipping it back shows the product as it really is. V09 has no burned-in text.
FIX = dict(bf.CROP, unmirror='hflip')

GRADE = ("eq=contrast=1.06:saturation=1.06:brightness=-0.012,"
         "colorbalance=rm=0.03:gm=0.005:bm=-0.03:rh=0.02:bh=-0.015,vignette=PI/5")

# (clip, source in, beats, speed, crop, push-in) in timeline order.
# Checked frame by frame: no shot shows the word "Dyson" (Arabic or English), a price, or mirrored product text.
# V09 is flipped back to its true orientation ("unmirror").
# V03 (mirrored box that prints "Dyson") and V11 before 8.0 s or between 10.0 and 12.5 s (box edge text) are not used.
SHOTS = [
    # 0-4  song intro: the rose-gold 4 over the hero shot
    ('V11', 14.0, 2, 0.9, None, .06),
    ('V11', 12.6, 2, 1, None, .06),  # starts after the clip's own cut at 12.57 s
    # 4-8  first groove: a family of 50,000, four results, one per beat
    ('V08', 2.6, 1, 1, None, .05),
    ('V09', 11.6, 1, 1, 'unmirror', .05),
    ('V01', 6.0, 1, 1, None, .05),
    ('V10', 4.95, 1, 1, None, .05),
    # 8-11 our goal: products chosen with care
    ('V11', 8.35, 2, 1, None, .06),
    ('V10', 6.55, 1, 1, None, .06),
    # 11-13 our only aim: your trust
    ('V05', 0.2, 2, 1, None, .06),
    # 13-17 thank you
    ('V09', 13.2, 2, 1, 'unmirror', .05),
    ('V01', 6.85, 2, 1, None, .05),
    # 17-20 song break: celebrities, holding the device. The clip's own cut (4.50 s) lands on beat 19.
    ('V09', 3.217, 3, 1, 'unmirror', .04),
    # 20-24 second groove: the results, cut on the beat and on the off-beat accents
    ('V09', 12.3, 1, 1, 'unmirror', .05),
    ('V10', 6.2, .5, 1, None, .05), ('V10', 5.65, .5, 1, None, .05),
    ('V08', 1.95, .5, 1, None, .05), ('V08', 0.3, .5, 1, None, .05),
    ('V12', 2.2, .5, 1, 'v12_nolabel', .05), ('V12', 4.4, .5, 1, 'v12_nolabel', .05),
    # 24-28 the products
    ('V02', 9.6, 1, 1, None, .07),
    ('V12', 3.0, .5, 1, 'v12_nolabel', .07),
    ('V11', 15.56, .5, 1, None, .07),  # ends before the clip's logo animation at 16.0 s
    ('V04', 1.0, 2.5, 1, 'v04_nobanner', .07),  # runs under the pink end card so no frame freezes
]


def cut(src_dir, out, bpm, off):
    """Trim each shot to its exact frames on the beat grid, push in slowly, grade, then join with hard cuts."""
    spb = 60 / bpm
    cmd, parts, beat = ['ffmpeg', '-y', '-loglevel', 'error'], [], 0
    for i, (clip, t0, beats, speed, crop, zoom) in enumerate(SHOTS):
        f0, f1 = round((off + beat * spb) * 30), round((off + (beat + beats) * spb) * 30)
        if i == 0:
            f0 = 0
        n = f1 - f0
        path = next(os.path.join(src_dir, f) for f in os.listdir(src_dir) if f.startswith(clip + '.'))
        # A shot that runs past the end of its clip would come out short and push every later cut off the beat.
        length = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                                      capture_output=True, text=True, check=True).stdout)
        if t0 + n / 30 * speed > length - 0.04:
            sys.exit(f'{clip} at {t0} s needs {n / 30 * speed:.2f} s but the clip ends at {length:.2f} s')
        cmd += ['-ss', str(t0), '-t', str(n / 30 * speed + 0.2), '-i', path]
        d = n / 30
        chain = [f'setpts=(PTS-STARTPTS)/{speed}', 'fps=30', f'trim=end_frame={n}', 'setpts=PTS-STARTPTS']
        if crop:
            chain.append(FIX[crop])
        chain += ['scale=1080:1920:flags=lanczos', 'setsar=1',
                  f"scale=w='2*trunc(540*(1+{zoom}*t/{d:.4f}))':h=-2:eval=frame:flags=bicubic", 'crop=1080:1920',
                  'unsharp=5:5:0.45', GRADE, 'format=yuv420p']
        parts.append(f'[{i}:v]' + ','.join(chain) + f'[s{i}]')
        beat += beats
    total = (off + TOTAL_BEATS * spb)
    graph = ';'.join(parts) + ';' + ''.join(f'[s{i}]' for i in range(len(SHOTS)))
    graph += f'concat=n={len(SHOTS)}:v=1:a=0,tpad=stop_mode=clone:stop_duration={total}[v]'
    bf.run(cmd + ['-filter_complex', graph, '-map', '[v]', '-t', f'{total:.3f}', '-an',
                  '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', out])
    return total


def compose(foot, gfx, medallion, out, total, logo_t):
    graph = ('[0:v]fps=30,format=yuv420p,setsar=1[f];[1:v]format=rgba[g];[f][g]overlay=eof_action=pass:format=auto[b];'
             f"[2:v]format=rgba,fade=t=in:st={logo_t:.3f}:d=0.5:alpha=1[m];[b][m]overlay=enable='gte(t,{logo_t:.3f})',format=yuv420p[v]")
    bf.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', foot, '-i', gfx, '-loop', '1', '-t', f'{total:.3f}', '-i', medallion,
            '-f', 'lavfi', '-t', f'{total:.3f}', '-i', 'anullsrc=r=48000:cl=stereo',
            '-filter_complex', graph, '-map', '[v]', '-map', '3:a', '-c:a', 'aac', '-b:a', '128k', '-t', f'{total:.3f}',
            '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
            '-r', '30', '-movflags', '+faststart', out])


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    src, work, out = args[:3]
    bpm = float(args[3]) if len(args) > 3 else 93.546
    off = float(args[4]) if len(args) > 4 else 0.441
    here = os.path.dirname(os.path.abspath(__file__))
    foot = os.path.join(work, 'foot_v2.mp4')
    total = cut(src, foot, bpm, off)
    gfx = os.path.join(work, 'gfx_v2.mov')
    if not ('--reuse-gfx' in sys.argv and os.path.exists(gfx)):
        bf.run(['node', os.path.join(here, 'render.js'), 'alpha4', gfx, str(bpm), str(off), f'{total:.3f}'])
    compose(foot, gfx, os.path.join(work, 'medallion.png'), out, total, off + LOGO_BEAT * 60 / bpm)


if __name__ == '__main__':
    main()

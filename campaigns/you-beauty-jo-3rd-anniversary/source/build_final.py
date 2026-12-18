#!/usr/bin/env python3
"""Assemble the YOU BEAUTY JO 3rd anniversary reel and story teaser from real footage.

Usage:
  python3 build_final.py <footage_dir> <work_dir> <exports_dir>

<footage_dir> holds the supplied clips renamed V01..V12 (see FOOTAGE below).
<work_dir> must already hold the graphics layers made by render.js:
  gfx_reel.mov (alpha, starts at 3.0 s), as.mov (alpha, story, starts at 2.4 s),
  medallion.png and reply.png (render.js asset ...).
No product, logo or message is generated: every picture comes from the supplied clips.
"""
import os, subprocess, sys

FOOTAGE = {  # short name: uploaded file
    'V01': '1416c828-f33cdf98c6da45ac9b7998859fe08818.mov',  # bob hair, talking, old pink watermark
    'V02': '16bc9baa-e7714daaf13649439aa882a393a16e46.mov',  # ENZO pink/blue hot air brush
    'V03': '198d01a2-0268ea7d59444e67bfa444a06a17e8de.mov',  # ENZO V8 box, old pink watermark
    'V04': '1af891c0-d8f8f57e116541508866923be7293bd7.mov',  # pink hoodie, hot air brush, "YOU BEAUTY" banner
    'V05': '21db2d8f-596f8ac37cb34d5f8c33b1a5eaaac39d.mov',  # bag + ENZO V5 unboxing, 60 fps
    'V06': '492d56d4-7c72129105b6425a8e5b9c7236837eb9.mov',  # Bana story: price text on every frame, NOT USED
    'V07': '653649fb-7c72129105b6425a8e5b9c7236837eb9.mov',  # Bana: price line (cropped out) + real reply
    'V08': '6dddb689-07c2f3c72587469bbb1ea04615993b6c.mov',  # blonde curls, burgundy styler
    'V09': '82248e13-596f8ac37cb34d5f8c33b1a5eaaac39d.mov',  # rollers, black ENZO multi-styler, waves
    'V10': '9bdc3f97-e6cf11deeead41c994f6f577868b287f.mov',  # round brush, ENZO beige dryer
    'V11': 'b8c2cd31-3dacb9ac91c64171b6c9c6cc78ddf5e1.mp4',  # copper straightener macro + brand outro (logo)
    'V12': 'c288e062-07c2f3c72587469bbb1ea04615993b6c.mov',  # bag + burgundy styler set
}

GRADES = {
    'vintage': "eq=saturation=0.55:contrast=1.03:brightness=0.01,"
               "colorbalance=rs=0.10:gs=0.03:bs=-0.10:rm=0.08:gm=0.02:bm=-0.08,"
               "curves=all='0/0.06 1/0.96',noise=alls=12:allf=t+u,vignette=PI/4.5",
    'luxe': "eq=contrast=1.08:saturation=1.03:brightness=-0.015,vignette=PI/5",
    'warm': "colorbalance=rm=0.04:bm=-0.03,eq=contrast=1.04:saturation=1.02",
    'celebrate': "eq=contrast=1.05:saturation=1.07,colorbalance=rh=0.03:bh=-0.02",
}
CROP = {  # source fixes that remove burned-in prices, banners or a song label (never on the product)
    'v07_noprice': 'crop=554:985:30:0',   # drops "and outside Amman 2 JD" line and stickers
    'v04_nobanner': 'crop=557:990:81:290',  # drops the "YOU BEAUTY" banner
    'v12_nolabel': 'delogo=x=490:y=396:w=182:h=26',  # hides the Instagram song label "Ron B · Best of summer"
}

# (clip, source in, source duration, speed, grade, crop) in timeline order. Reel footage starts at 3.0 s.
REEL = [
    # SCENE 02, the beginning (3.0 to 9.0)
    ('V03', 0.0, 2.0, 1, 'vintage', None),
    ('V01', 5.6, 2.0, 1, 'vintage', None),
    ('V05', 0.15, 2.0, 1, 'vintage', None),  # V12 opening shows the brand bag mirrored, so it is not used
    # SCENE 03, the quality (9.0 to 17.0)
    ('V10', 5.6, 1.6, 1, 'luxe', None),
    ('V02', 4.6, 1.6, 1, 'luxe', None),
    ('V11', 8.3, 1.6, 1, 'luxe', None),  # not 0.0: the box sleeve prints another brand's name legibly
    ('V11', 6.0, 1.6, 1, 'luxe', None),
    ('V09', 3.1, 1.6, 1, 'luxe', None),
    # SCENE 04, the trust (17.0 to 26.0)
    ('V09', 9.6, 2.0, 1, 'warm', None),
    ('V08', 0.3, 2.0, 1, 'warm', None),
    ('V07', 14.2, 2.85, 1, 'warm', 'v07_noprice'),
    ('V04', 0.3, 2.15, 1, 'warm', 'v04_nobanner'),
    # SCENE 05, the celebration (26.0 to 35.0)
    # V05 after 2.18 s is mirrored: the bag script and the box read backwards, and flipped back the box
    # shows a sticker naming another brand. Those moments are not used.
    ('V12', 2.0, 1.68, 1.4, 'celebrate', 'v12_nolabel'),
    ('V09', 6.5, 1.0, 1, 'celebrate', None),
    ('V11', 12.6, 1.0, 1, 'celebrate', None),
    ('V02', 6.8, 1.2, 1, 'celebrate', None),
    ('V10', 0.3, 1.2, 1, 'celebrate', None),
    ('V11', 3.35, 2.61, 0.75, 'celebrate', None),
]
# Story teaser footage starts at 2.6 s.
STORY = [
    ('V03', 0.0, 2.4, 1, 'vintage', None),
    ('V10', 5.6, 0.8, 1, 'luxe', None),
    ('V11', 8.4, 0.8, 1, 'luxe', None),
    ('V11', 6.2, 0.8, 1, 'luxe', None),
    ('V09', 3.3, 0.8, 1, 'luxe', None),
    ('V09', 10.4, 1.2, 1, 'warm', None),
    ('V07', 14.6, 1.4, 1, 'warm', 'v07_noprice'),
]


def run(cmd):
    print('$', ' '.join(cmd)[:220])
    subprocess.run(cmd, check=True)


def cut(segments, src_dir, out, pad, crf=12):
    """Trim, speed, crop, upscale and grade each clip, then join them with hard cuts."""
    cmd, parts = ['ffmpeg', '-y', '-loglevel', 'error'], []
    for i, (clip, t0, dur, speed, grade, crop) in enumerate(segments):
        path = next(os.path.join(src_dir, f) for f in os.listdir(src_dir) if f.startswith(clip + '.'))
        cmd += ['-ss', str(t0), '-t', str(dur), '-i', path]
        chain = [f'setpts=(PTS-STARTPTS)/{speed}', 'fps=30']
        if crop:
            chain.append(CROP[crop])
        chain += ['scale=1080:1920:flags=lanczos', 'setsar=1', 'unsharp=5:5:0.5', GRADES[grade], 'format=yuv420p']
        parts.append(f'[{i}:v]' + ','.join(chain) + f'[s{i}]')
    graph = ';'.join(parts) + ';' + ''.join(f'[s{i}]' for i in range(len(segments)))
    graph += f'concat=n={len(segments)}:v=1:a=0,tpad=stop_mode=clone:stop_duration={pad}[v]'
    run(cmd + ['-filter_complex', graph, '-map', '[v]', '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), out])


def sfx(work, cues, total, out):
    """Build a quiet sound-design bed from synthesized sounds (no licensed audio needed)."""
    sounds = {
        'riser': "anoisesrc=color=pink:d=1.8:a=0.5,highpass=f=400,afade=t=in:d=1.5:curve=exp,afade=t=out:st=1.5:d=0.3",
        'sub': "aevalsrc='0.9*sin(2*PI*48*t)*exp(-3*t)':d=1.5:s=48000",
        'shimmer': "aevalsrc='0.25*(sin(2*PI*2637*t)+sin(2*PI*3136*t)+0.7*sin(2*PI*3951*t))*(0.5+0.5*sin(2*PI*11*t))*exp(-2.2*t)*min(1,t*12)':d=1.6:s=48000",
        'chime': "aevalsrc='0.3*(sin(2*PI*1046.5*t)+0.8*sin(2*PI*1318.5*t)+0.7*sin(2*PI*1568*t)+0.4*sin(2*PI*2093*t))*exp(-1.6*t)*min(1,t*80)':d=3:s=48000",
        'whoosh': "anoisesrc=color=pink:d=0.9:a=0.6,bandpass=f=900:width_type=h:w=1400,afade=t=in:d=0.55:curve=esin,afade=t=out:st=0.55:d=0.35",
        'pop': "aevalsrc='0.4*sin(2*PI*(700+500*exp(-30*t))*t)*exp(-25*t)':d=0.25:s=48000",
        'confetti': "anoisesrc=color=white:d=1.2:a=0.5,highpass=f=4000,afade=t=out:d=1.15:curve=exp",
        'crackle': "aevalsrc='if(lt(random(0),0.0015),random(1)*0.8-0.4,0)':d=6:s=48000,lowpass=f=5000",
    }
    for name, src in sounds.items():
        run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', src, '-ar', '48000', '-ac', '1', os.path.join(work, f'sfx_{name}.wav')])
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f"anoisesrc=color=pink:d={total}:a=0.004,lowpass=f=2000"]
    parts, labels = [], ['[0:a]']
    for i, (t, name, db) in enumerate(cues, start=1):
        cmd += ['-i', os.path.join(work, f'sfx_{name}.wav')]
        ms = int(t * 1000)
        parts.append(f'[{i}:a]volume={db}dB,adelay={ms}|{ms}[c{i}]')
        labels.append(f'[c{i}]')
    graph = ';'.join(parts) + ';' + ''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=first,alimiter=limit=0.7,pan=stereo|c0=c0|c1=c0[a]'
    run(cmd + ['-filter_complex', graph, '-map', '[a]', '-t', str(total), '-ar', '48000', out])


def compose(hook, foot, finale, gfx, gfx_start, reply, medallion, audio, out, total, cut1, cut2, reply_win, logo_t):
    """hook plate -> footage (crossfade at cut1) -> finale plate (crossfade at cut2), plus graphics, reply card and logo."""
    norm = 'fps=30,format=yuv420p,setsar=1,settb=AVTB'
    graph = (
        f'[0:v]{norm}[h];[1:v]{norm}[f];[2:v]{norm}[e];'
        f'[h][f]xfade=transition=fade:duration=0.3:offset={cut1}[b1];'
        f'[b1][e]xfade=transition=fade:duration=0.6:offset={cut2}[b2];'
        f'[3:v]setpts=PTS-STARTPTS+{gfx_start}/TB,format=rgba[g];'
        f'[b2][g]overlay=eof_action=pass:format=auto[b3];'
    )
    if reply:
        a, b = reply_win
        graph += (f'[4:v]format=rgba,fade=t=in:st={a}:d=0.6:alpha=1,fade=t=out:st={b - 0.4}:d=0.4:alpha=1[r];'
                  f"[b3][r]overlay=x=0:y='60*max(0\\,1-(t-{a})/0.6)':enable='between(t,{a},{b})'[b4];")
    else:
        graph += '[b3]null[b4];'
    graph += (f'[5:v]format=rgba,fade=t=in:st={logo_t}:d=1.0:alpha=1[m];'
              f"[b4][m]overlay=enable='gte(t,{logo_t})',format=yuv420p[v]")
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', hook, '-i', foot, '-i', finale, '-i', gfx,
           '-loop', '1', '-t', str(total), '-i', reply or medallion,
           '-loop', '1', '-t', str(total), '-i', medallion]
    maps = ['-map', '[v]']
    if audio:
        cmd += ['-i', audio]
        maps += ['-map', '6:a', '-c:a', 'aac', '-b:a', '320k']
    run(cmd + ['-filter_complex', graph] + maps + ['-t', str(total), '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
               '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', '30', '-movflags', '+faststart', out])


def main():
    src, work, exp = sys.argv[1:4]
    video = os.path.join(exp, 'video')
    # Reel
    cut(REEL, src, os.path.join(work, 'foot_reel.mp4'), 0.6)
    reel_cues = [(0.0, 'riser', -20), (0.15, 'sub', -14), (0.6, 'shimmer', -24), (2.8, 'whoosh', -20),
                 (3.0, 'crackle', -30), (8.8, 'whoosh', -26), (16.8, 'whoosh', -26), (21.4, 'pop', -26),
                 (25.8, 'whoosh', -26), (29.0, 'confetti', -24), (29.0, 'chime', -24), (34.7, 'whoosh', -22),
                 (35.0, 'sub', -20), (37.7, 'shimmer', -22), (37.7, 'chime', -20)]
    sfx(work, reel_cues, 44, os.path.join(work, 'sfx_reel.wav'))
    compose(os.path.join(video, '04_hook-0-3s_PLATE.mp4'), os.path.join(work, 'foot_reel.mp4'),
            os.path.join(video, '05_finale-35-44s_PLATE-no-logo.mp4'), os.path.join(work, 'gfx_reel.mov'), 3.0,
            os.path.join(work, 'reply.png'), os.path.join(work, 'medallion.png'), os.path.join(work, 'sfx_reel.wav'),
            os.path.join(video, 'YOUBEAUTY_3Y_Reel_v1_SFX-only.mp4'), 44, 3.0, 34.8, (21.4, 25.7), 37.7)
    # Story teaser: hook and end card are cut from the story animatic renders made without the guide
    cut(STORY, src, os.path.join(work, 'foot_story.mp4'), 0.6)
    story_cues = [(0.0, 'riser', -20), (0.1, 'sub', -14), (0.4, 'shimmer', -24), (2.4, 'whoosh', -20),
                  (2.6, 'crackle', -30), (4.8, 'whoosh', -26), (8.0, 'whoosh', -26), (10.6, 'whoosh', -22),
                  (11.2, 'confetti', -24), (12.0, 'shimmer', -22), (12.0, 'chime', -20)]
    sfx(work, story_cues, 15, os.path.join(work, 'sfx_story.wav'))
    compose(os.path.join(work, 'story_hook.mp4'), os.path.join(work, 'foot_story.mp4'),
            os.path.join(work, 'story_end.mp4'), os.path.join(work, 'as.mov'), 2.4,
            None, os.path.join(work, 'medallion.png'), os.path.join(work, 'sfx_story.wav'),
            os.path.join(video, 'YOUBEAUTY_3Y_Story-Teaser_v1.mp4'), 15, 2.6, 10.6, None, 12.0)


if __name__ == '__main__':
    main()

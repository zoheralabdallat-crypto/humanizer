#!/usr/bin/env python3
"""Build the CapCut package for the YOU BEAUTY JO 3rd anniversary reel and story.

Usage:
  python3 build_capcut.py <footage_dir> <work_dir> <exports_dir> <package_dir> [zip_path]

It reuses the shot lists and grades in build_final.py, so the clips match the v1 edit frame for frame.
The package holds clean graded clips, plates, text PNGs, scrims, the logo seal, the reply card,
sound effects, subtitles and a timeline CSV. The Arabic guide (CAPCUT-GUIDE.md) explains the edit.
"""
import csv, os, shutil, sys, zipfile

from PIL import Image, ImageDraw

import build_final as bf

# Short labels for file names, one per REEL row.
REEL_LABELS = ['box-enzo-v8', 'bob-hair', 'hair-result', 'round-brush-dryer', 'hot-air-brush',
               'straightener-enzo', 'straightener-glide', 'multistyler-rollers', 'waves-result',
               'blonde-curls', 'bana-reply', 'hoodie-brush', 'styler-set-tray', 'multistyler-curl',
               'straightener-close', 'brush-close', 'dryer-close', 'enzo-box-open-slow']
STORY_LABELS = ['box-enzo-v8', 'round-brush-dryer', 'straightener-enzo', 'straightener-glide',
                'multistyler-rollers', 'waves-result', 'bana-reply']

# Reel text overlays: id, start, end, what it says (from engine.html CFG.reel.texts).
REEL_TEXTS = [
    ('s01_en', 1.2, 2.95, '3 Years of Beauty'),
    ('s01_ar', 1.6, 2.95, 'ثلاث سنين مرقوا… وكأنهم مبارح'),
    ('s02_ar', 3.6, 8.7, 'كل حكاية نجاح بتبلّش بحلم.'),
    ('s03_ar', 9.5, 16.7, 'جودة بتستاهلوها.'),
    ('s03_en', 10.1, 16.7, 'Quality Without Compromise'),
    ('s04_ar', 17.6, 25.7, 'ثقتكم فينا… أكبر إنجازاتنا.'),
    ('s04_en', 18.2, 25.7, 'Built on Trust'),
    ('s05_en', 29.4, 34.8, '3 Years Together'),
    ('s05_ar', 30.4, 34.8, 'ثلاث سنين من النجاح… بفضلكم.'),
    ('s06_ar', 38.8, 44.0, 'لسّا الحكاية بأولها… والقادم أجمل.'),
    ('s06_en', 40.0, 44.0, 'The Best Is Yet to Come.'),
]
REEL_SCRIMS = [('top', 3.0, 9.0), ('bottom', 9.0, 17.0), ('top', 17.0, 26.0), ('mid', 28.8, 35.0)]
STORY_TEXTS = [  # the story reuses the reel PNGs where the words are the same
    ('s01_en', 1.0, 2.5, '3 Years of Beauty'),
    ('s01_ar', 1.3, 2.5, 'ثلاث سنين مرقوا… وكأنهم مبارح'),
    ('s02_ar', 2.9, 4.9, 'كل حكاية نجاح بتبلّش بحلم.'),
    ('s03_ar', 5.2, 8.1, 'جودة بتستاهلوها.'),
    ('s04_ar', 8.4, 10.7, 'ثقتكم فينا… أكبر إنجازاتنا.'),
    ('st05_ar', 12.4, 15.0, 'ترقّبوا… احتفالنا بثلاث سنين'),
    ('st05_en', 13.1, 15.0, 'Something Beautiful Is Coming'),
]
STORY_SCRIMS = [('top', 2.6, 5.0), ('bottom', 5.0, 8.2), ('top', 8.2, 10.8)]


def mmss(t):
    return f'{int(t // 60):02d}:{t % 60:05.2f}'


def tag(t):
    return f'{t:05.2f}'.replace('.', 's')


def scrim(kind, out):
    """Recreate the engine's dark gradients (#0A0507) as full-frame transparent PNGs."""
    w, h = 1080, 1920
    im = Image.new('RGBA', (w, h), (10, 5, 7, 0))
    px = im.load()
    if kind in ('top', 'bottom'):
        stops = [(0, .72), (.30, .35), (.48, 0)] if kind == 'top' else [(0, .78), (.32, .45), (.55, 0)]
        for y in range(h):
            p = y / h if kind == 'top' else 1 - y / h
            a = 0.0
            for (p0, a0), (p1, a1) in zip(stops, stops[1:]):
                if p0 <= p <= p1:
                    a = a0 + (a1 - a0) * (p - p0) / (p1 - p0)
            for x in range(w):
                px[x, y] = (10, 5, 7, int(a * 255))
    else:  # radial ellipse 90% x 26% at 50% 46%
        cx, cy, rx, ry = w * .5, h * .46, w * .9, h * .26
        for y in range(h):
            for x in range(w):
                d = (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) ** .5
                a = .62 + (.25 - .62) * d / .6 if d < .6 else (.25 * (1 - (d - .6) / .4) if d < 1 else 0)
                px[x, y] = (10, 5, 7, int(a * 255))
    im.save(out)


def clip(seg, src, out):
    bf.cut([seg], src, out, 0, crf=16)


def main():
    src, work, exp, pkg = sys.argv[1:5]
    zip_path = sys.argv[5] if len(sys.argv) > 5 else None
    video = os.path.join(exp, 'video')
    dirs = {k: os.path.join(pkg, k) for k in
            ['01_REEL_CLIPS', '02_STORY_CLIPS', '03_TEXT', '04_BRAND', '05_AUDIO', '06_SUBTITLES']}
    for d in dirs.values():
        os.makedirs(d, exist_ok=True)

    rows = []
    # 01: reel clips, exact length, in timeline order
    shutil.copy(os.path.join(video, '04_hook-0-3s_PLATE.mp4'), os.path.join(dirs['01_REEL_CLIPS'], 'C00_00s00-03s00_hook-plate.mp4'))
    rows.append(['C00', 'hook plate (graphics)', 0.0, 3.0, 'Mix 0.3 s into C01'])
    t = 3.0
    for i, (seg, label) in enumerate(zip(bf.REEL, REEL_LABELS), start=1):
        clip_id, t0, dur, speed, grade, crop = seg
        length = round(dur / speed, 2)
        name = f'C{i:02d}_{tag(t)}-{tag(t + length)}_{clip_id}_{label}.mp4'
        clip(seg, src, os.path.join(dirs['01_REEL_CLIPS'], name))
        note = f'source {clip_id} from {t0:.2f} s, speed {speed}x, grade {grade}' + (f', crop {crop}' if crop else '')
        rows.append([f'C{i:02d}', label, round(t, 2), round(t + length, 2), note])
        t += length
    fin = len(bf.REEL) + 1
    shutil.copy(os.path.join(video, '05_finale-35-44s_PLATE-no-logo.mp4'),
                os.path.join(dirs['01_REEL_CLIPS'], f'C{fin:02d}_34s80-44s00_finale-plate.mp4'))
    rows.append([f'C{fin:02d}', 'finale plate (no logo)', 34.8, 44.0, 'Mix 0.6 s from the last clip'])

    # 02: story clips
    t = 2.6
    for i, (seg, label) in enumerate(zip(bf.STORY, STORY_LABELS), start=1):
        clip_id = seg[0]
        length = round(seg[2] / seg[3], 2)
        clip(seg, src, os.path.join(dirs['02_STORY_CLIPS'], f'S{i:02d}_{tag(t)}-{tag(t + length)}_{clip_id}_{label}.mp4'))
        t += length
    shutil.copy(os.path.join(work, 'story_hook.mp4'), os.path.join(dirs['02_STORY_CLIPS'], 'S00_00s00-02s90_hook-plate.mp4'))
    shutil.copy(os.path.join(work, 'story_end.mp4'), os.path.join(dirs['02_STORY_CLIPS'], 'S08_10s60-15s00_end-plate.mp4'))

    # 03: text PNGs (full frame, already in position) and scrims
    for tid, a, b, txt in REEL_TEXTS:
        shutil.copy(os.path.join(exp, 'text-overlays', f'{tid}.png'), os.path.join(dirs['03_TEXT'], f'REEL_{tag(a)}-{tag(b)}_{tid}.png'))
        rows.append([tid, txt, a, b, 'text PNG, fade in 0.5 s'])
    for tid, a, b, txt in STORY_TEXTS:
        shutil.copy(os.path.join(exp, 'text-overlays', f'{tid}.png'), os.path.join(dirs['03_TEXT'], f'STORY_{tag(a)}-{tag(b)}_{tid}.png'))
    for kind in ('top', 'bottom', 'mid'):
        scrim(kind, os.path.join(dirs['03_TEXT'], f'SCRIM_{kind}.png'))
    for kind, a, b in REEL_SCRIMS:
        rows.append([f'scrim_{kind}', 'dark gradient behind text', a, b, 'opacity 100 %, fade 0.3 s'])

    # 04: brand assets taken from the brand's own outro and a real customer reply
    shutil.copy(os.path.join(work, 'medallion.png'), os.path.join(dirs['04_BRAND'], 'LOGO-SEAL_from-official-outro.png'))
    shutil.copy(os.path.join(work, 'reply.png'), os.path.join(dirs['04_BRAND'], 'REPLY-CARD_bana.png'))
    shutil.copy(os.path.join(exp, 'stills', '06_reel-cover_FINAL.png'), os.path.join(dirs['04_BRAND'], 'REEL-COVER_1080x1920.png'))
    rows.append(['reply', 'REPLY-CARD_bana.png', 21.4, 25.7, 'fade in 0.6 s + slide up, fade out 0.4 s'])
    rows.append(['logo', 'LOGO-SEAL_from-official-outro.png', 37.7, 44.0, 'fade in 1.0 s'])

    # 05: sound design (no licensed music inside)
    shutil.copy(os.path.join(work, 'sfx_reel.wav'), os.path.join(dirs['05_AUDIO'], 'SFX-BED_reel_44s.wav'))
    shutil.copy(os.path.join(work, 'sfx_story.wav'), os.path.join(dirs['05_AUDIO'], 'SFX-BED_story_15s.wav'))
    for f in sorted(os.listdir(work)):
        if f.startswith('sfx_') and f.endswith('.wav') and f not in ('sfx_reel.wav', 'sfx_story.wav'):
            shutil.copy(os.path.join(work, f), os.path.join(dirs['05_AUDIO'], f.replace('sfx_', 'SFX_')))

    # 06: subtitles
    shutil.copy(os.path.join(exp, 'subtitles_ar.srt'), os.path.join(dirs['06_SUBTITLES'], 'subtitles_ar.srt'))

    rows.sort(key=lambda r: (r[2], r[0]))
    with open(os.path.join(pkg, 'TIMELINE_reel.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['id', 'item', 'start_s', 'end_s', 'start_mmss', 'end_mmss', 'note'])
        for r in rows:
            w.writerow([r[0], r[1], r[2], r[3], mmss(r[2]), mmss(r[3]), r[4]])

    # Optional zip for download: the package plus the finished v1 files (fast route) and the guide
    if zip_path:
        guide = os.path.join(os.path.dirname(os.path.abspath(pkg)), 'CAPCUT-GUIDE.md')
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_STORED) as z:
            for name in ['YOUBEAUTY_3Y_Reel_v1_SFX-only.mp4', 'YOUBEAUTY_3Y_Story-Teaser_v1.mp4']:
                z.write(os.path.join(video, name), f'00_FINAL_v1/{name}')
            if os.path.exists(guide):
                z.write(guide, 'CAPCUT-GUIDE.md')
            for root, _, files in os.walk(pkg):
                for f in sorted(files):
                    full = os.path.join(root, f)
                    z.write(full, os.path.relpath(full, pkg))


if __name__ == '__main__':
    main()

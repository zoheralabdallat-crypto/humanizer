"""Snap the reel's cut points to the beats of a song.

The song is used only to measure its rhythm. It is never mixed into an export,
because the client adds the song inside Instagram.

Usage:
    python3 beat_sync.py <song audio or video> [song_start_seconds] [--json out.json]

song_start_seconds is the point in the song that Instagram will play at 0:00
of the reel. The script prints the tempo, the beat grid, and for each current
cut the nearest beat, then a snapped cut list ready for build_final.py.
"""
import json
import sys

import librosa
import numpy as np

REEL_LEN = 44.0
FOOTAGE_START = 3.0  # footage starts after the hook plate
# Current cut points of the v1 reel (end of each clip), from build_final.REEL.
CUTS = [5, 7, 9, 10.6, 12.2, 13.8, 15.4, 17, 19, 21, 23.85, 26,
        27.2, 28.2, 29.2, 30.4, 31.6, 35.08]
# Scene boundaries must land on a downbeat (first beat of a bar).
SCENE_CUTS = {9, 17, 26, 35.08}
LOGO_HIT = 37.7  # medallion appears; should land on a strong accent


def analyse(path, start):
    y, sr = librosa.load(path, sr=22050, mono=True, offset=start, duration=REEL_LEN + 2)
    onset = librosa.onset.onset_strength(y=y, sr=sr)
    tempo, beats = librosa.beat.beat_track(onset_envelope=onset, sr=sr, units='time')
    tempo = float(np.atleast_1d(tempo)[0])
    beats = np.asarray(beats, dtype=float)
    # Accent strength at each beat, used to pick bar downbeats and the logo hit.
    frames = librosa.time_to_frames(beats, sr=sr)
    frames = np.clip(frames, 0, len(onset) - 1)
    # Peak accent within two frames of each beat: the tracked beat can sit a frame off the onset peak.
    strength = np.array([onset[max(f - 2, 0):f + 3].max() for f in frames])
    # Downbeat phase: the beat offset (0-3) whose beats are loudest on average.
    phase = int(np.argmax([strength[p::4].mean() if len(strength[p::4]) else 0 for p in range(4)]))
    downbeats = beats[phase::4]
    return tempo, beats, downbeats, strength


def nearest(grid, t):
    i = int(np.argmin(np.abs(grid - t)))
    return float(grid[i])


def snap(beats, downbeats):
    out, last = [], FOOTAGE_START
    for c in CUTS:
        grid = downbeats if c in SCENE_CUTS else beats
        s = nearest(grid[grid > last + 0.5], c) if np.any(grid > last + 0.5) else c
        out.append(round(s, 3))
        last = s
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    path = args[0]
    start = float(args[1]) if len(args) > 1 else 0.0
    tempo, beats, downbeats, strength = analyse(path, start)
    snapped = snap(beats, downbeats)
    strong = beats[np.argsort(strength)[::-1][:12]]
    logo = nearest(np.sort(strong[(strong > 36) & (strong < 39.5)]) if np.any((strong > 36) & (strong < 39.5)) else beats, LOGO_HIT)

    print(f'tempo: {tempo:.1f} BPM, beat = {60 / tempo:.3f} s, bar = {240 / tempo:.3f} s')
    # v2 reel: one straight beat grid. Fit it to every tracked beat, then start it on the first downbeat.
    k = np.arange(len(beats))
    spb, b0 = np.polyfit(k, beats, 1)
    first = b0 + spb * (int(np.searchsorted(beats, downbeats[0])) if len(downbeats) else 0)
    while first - 4 * spb >= -0.02:  # the tracker can skip the opening beats: step back whole bars
        first -= 4 * spb
    first = max(first, 0.0)
    print(f'V2 {60 / spb:.3f} {first:.3f}   (build_v2.py bpm and first downbeat)')
    print(f'beats in reel: {len(beats)}, downbeats: {len(downbeats)}')
    print('\ncut     ->  snapped   shift')
    for c, s in zip(CUTS, snapped):
        tag = ' (scene, downbeat)' if c in SCENE_CUTS else ''
        print(f'{c:6.2f}  ->  {s:6.3f}   {s - c:+.3f}{tag}')
    print(f'\nlogo hit: {LOGO_HIT} -> {logo:.3f}')
    durs, prev = [], FOOTAGE_START
    for s in snapped:
        durs.append(round(s - prev, 3))
        prev = s
    print('clip durations for build_final.REEL:', durs)

    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        json.dump({'tempo': tempo, 'song_start': start, 'beats': beats.round(3).tolist(),
                   'downbeats': downbeats.round(3).tolist(), 'cuts': snapped,
                   'durations': durs, 'logo_hit': logo}, open(out, 'w'), indent=1)
        print('wrote', out)


if __name__ == '__main__':
    main()

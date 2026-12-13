"""Reproduce the equal-runtime example with the supplied 12 s test clip."""
import argparse
import array
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

from timeline import same_timeline

ROOT = Path(__file__).resolve().parent
FPS, FRAMES, RATE = 24, 288, 48000
SOURCE_SHA256 = "60fe2c19f4a929be2bd056b7c5e1ee8f86b78b2759b599c6439d394e37f8d1cb"


def run(*args):
    return subprocess.run(args, stdout=subprocess.PIPE, check=True, timeout=90).stdout


def ff(*args):
    return run('ffmpeg', '-v', 'error', '-nostdin', '-n', *args)


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def probe(p):
    return json.loads(run('ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(p)))


def construct(source, folder, label, gap, width, frequency):
    # The second edit stays fixed at frame 192. Only the first one moves.
    pulse = array.array('h', [0]) * (RATE * FRAMES // FPS)
    duration = RATE // 10
    for cut in (96 + gap, 192):
        start = cut * RATE // FPS
        for i in range(duration):
            envelope = min(1.0, i/160, (duration-1-i)/160)
            pulse[start+i] = round(7900 * envelope * math.sin(math.tau*frequency*i/RATE))
    wav = folder / (label + '.wav')
    if sys.byteorder == 'big':
        pulse.byteswap()
    with wave.open(str(wav), 'wb') as f:
        f.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        f.writeframes(pulse.tobytes())
    final = folder / (label + '.mov')
    graph = (
        '[0:v]split=3[a][b][c];'
        f'[a]trim=end_frame=96,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop={gap}[u];'
        f'[b]trim=start_frame=96:end_frame={192-gap},setpts=PTS-STARTPTS[v];'
        '[c]trim=start_frame=192,setpts=PTS-STARTPTS[w];'
        f'[u][v][w]concat=n=3:v=1:a=0,scale={width}:-2,setsar=1,format=yuv420p[out]')
    ff('-i', str(source), '-i', str(wav), '-filter_complex', graph,
       '-map', '[out]', '-map', '1:a', '-map_metadata', '-1',
       '-c:v', 'libx264', '-crf', '20', '-preset', 'fast', '-threads', '3',
       '-r', str(FPS), '-c:a', 'pcm_s16le', str(final))
    return final


def picture_cuts(path):
    # Measure only a central patch, excluding the header, captions and timeline.
    width, height = 80, 32
    n = width * height
    raw = ff('-i', str(path), '-an', '-vf',
             'crop=iw*0.8:ih*0.57:iw*0.1:ih*0.25,scale=80:32,format=gray',
             '-f', 'rawvideo', '-')
    require(len(raw) == FRAMES*n, 'Expected 288 fully decoded video frames')
    prev = raw[:n]
    cuts = []
    for i in range(1, FRAMES):
        cur = raw[i*n:(i+1)*n]
        distance = sum(abs(x-y) for x, y in zip(prev, cur))/n
        if distance > 15:
            cuts.append(i)
        prev = cur
    return cuts


def audio_cues(path):
    pcm = array.array('h')
    pcm.frombytes(ff('-i', str(path), '-vn', '-ar', str(RATE), '-ac', '1', '-f', 's16le', '-'))
    if sys.byteorder == 'big':
        pcm.byteswap()
    n = RATE // FPS
    require(len(pcm) == FRAMES*n, 'Unexpected PCM duration')
    active = [max(pcm[f*n:(f+1)*n]) > 2000 for f in range(FRAMES)]
    return [f for f, a in enumerate(active) if a and (not f or not active[f-1])]


def experiment(folder):
    source = ROOT / "Twin-Jet.mp4"
    require(hashlib.sha256(source.read_bytes()).hexdigest() == SOURCE_SHA256, 'Wrong source clip')
    result = {}
    for label, gap, width, tone in [('target', 0, 640, 550), ('control', 0, 480, 880),
                                     ('recut', 12, 480, 880)]:
        p = construct(source, folder, label, gap, width, tone)
        stream_info = probe(p)
        v = next(s for s in stream_info['streams'] if s.get('codec_type') == 'video')
        require((int(v['nb_frames']), float(v['duration']), v['r_frame_rate'], float(v['start_time']))
                == (288, 12., '24/1', 0.), 'Video metadata mismatch')
        cuts = picture_cuts(p)
        pulses = audio_cues(p)
        require(cuts == pulses == [96+gap, 192], f'{label} source sync {cuts} / {pulses}')
        if label == 'target':
            baseline, base, primary = stream_info, cuts, p
        decision = same_timeline(baseline, stream_info)
        require(decision is True, 'Unexpected timeline result')
        combined = folder / ('copy_' + label + '.mov')
        ff('-i', str(primary), '-i', str(p), '-map', '0:v:0', '-map', '1:a:0',
           '-c', 'copy', '-map_metadata', '-1', str(combined))
        measured, actual = picture_cuts(combined), audio_cues(combined)
        require(measured == base and actual == pulses, 'Unexpected stream copy')
        delta = [a-b for a, b in zip(actual, measured)]
        result[label] = dict(frames=int(v['nb_frames']), fps=v['r_frame_rate'],
                             start_seconds=float(v['start_time']), seconds=float(v['duration']),
                             picture_cut_frames=cuts, audio_cue_frames=pulses,
                             copied_video_cut_frames=measured, copied_audio_cue_frames=actual,
                             same_timeline=decision, unchanged_audio_error_frames=delta,
                             unchanged_audio_error_ms=[round(i*1000/FPS, 1) for i in delta])
    require(result['control']['unchanged_audio_error_frames'] == [0, 0], 'Control changed')
    require(result['recut']['unchanged_audio_error_frames'] == [12, 0], 'Recut should differ')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--keep', type=Path, help='New directory for the generated test media')
    args = parser.parse_args()
    if args.keep:
        args.keep.mkdir(parents=True, exist_ok=False)
        data = experiment(args.keep)
    else:
        with tempfile.TemporaryDirectory(prefix='cue-check-') as path:
            data = experiment(Path(path))
    print(json.dumps(data, indent=2))

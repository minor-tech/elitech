"""Levels each narration line (quiet lines sit 2.5 dB under the urgent ones) and writes src/night/data/<video>.voice.json."""
import json, pathlib, re, subprocess, sys
R = pathlib.Path(__file__).resolve().parent.parent; v = sys.argv[1]; D = R / f'public/assets/audio/night/{v}'
L = {'alert': -14.5, 'turn': -15.5, 'convince': -15.5, 'grave': -17.0}; out = {}
for l in json.loads((R / 'src/night/data/scripts.json').read_text())[v]['lines']:
    p = D / f"{l['id']}.mp3"; e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(p), '-af', 'apad=pad_dur=1,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); t = D / '_t.mp3'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(p), '-af', f"highpass=f=70,volume={L[l['tone']] - i:.2f}dB,alimiter=limit=0.89:level=0", '-codec:a', 'libmp3lame', '-q:a', '1', str(t)], check=True); t.replace(p)
    out[l['id']] = json.loads((D / f"{l['id']}.json").read_text()); print(l['id'], l['tone'], f'{i:.1f} -> {L[l["tone"]]}')
(R / f'src/night/data/{v}.voice.json').write_text(json.dumps(out, indent=1))

"""Acted narration: one speaker, a different delivery for each part of the story.

Targets were measured on creators who hold attention (Dec 2026):
  alert    news opener (Dylan Page, 9-13M views): 5-8 semitones ABOVE the body, wide swing, no pauses
  grave    the bad news lands: low, slow, quiet
  turn     "now watch this": lifted, curious
  convince Hormozi-style: LOW, steady (narrow swing), quick, with short deliberate pauses
Each line gets several takes; the kept one says every word and sits closest to its tone's pitch, swing and pace.
Usage: python scripts/night_voices.py VIDEO [--only l1 l2] [--takes 5] [--shard 0/2]
"""
import argparse, json, math, pathlib, re, subprocess
from difflib import SequenceMatcher

ROOT = pathlib.Path(__file__).resolve().parent.parent
REF = ROOT / 'public/assets/audio/voice_refs/narrator_calm.wav'
#            generation settings                      target Hz, swing st, words/s, post pitch lift (st, formants kept)
TONES = {
    'alert':    (dict(exaggeration=1.0, cfg_weight=0.3, temperature=0.85), 178, 14, 3.6, 3.0),
    'grave':    (dict(exaggeration=0.45, cfg_weight=0.55, temperature=0.7), 108, 7, 2.6, -1.0),
    'turn':     (dict(exaggeration=0.75, cfg_weight=0.4, temperature=0.8), 148, 11, 3.2, 1.5),
    'convince': (dict(exaggeration=0.55, cfg_weight=0.35, temperature=0.7), 116, 7, 3.6, -0.5),
}
NUM = {'one': '1', 'two': '2', 'three': '3', 'ten': '10', 'eleven': '11', 'forty': '40', 'fifteen': '15', 'twenty': '20', 'eighteen': '18'}


def norm(s):
    s = s.lower().replace('m-pesa', 'mpesa').replace('m -pesa', 'mpesa').replace('11 .47', 'eleven forty seven').replace('11:47', 'eleven forty seven')
    s = s.replace('4 ,500', 'four thousand five hundred').replace('4,500', 'four thousand five hundred').replace('500', 'five hundred').replace("what's", 'what is')
    return re.findall(r"[a-z0-9']+", s)


def stats(path):
    import numpy as np, parselmouth
    f = parselmouth.Sound(str(path)).to_pitch_ac(0.01, 65, voicing_threshold=0.5, pitch_ceiling=420).selected_array['frequency']
    f = f[f > 0]
    return float(np.median(f)), 12 * math.log2(np.percentile(f, 90) / np.percentile(f, 10))


def shift(src, dst, st):
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(str(src))
    man = call(snd, 'To Manipulation', 0.01, 65, 500)
    pt = call(man, 'Extract pitch tier')
    call(pt, 'Multiply frequencies', snd.xmin, snd.xmax, 2 ** (st / 12))
    call([pt, man], 'Replace pitch tier')
    call(man, 'Get resynthesis (overlap-add)').save(str(dst), 'WAV')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('--only', nargs='*'); ap.add_argument('--takes', type=int, default=5); ap.add_argument('--shard', default='0/1')
    a = ap.parse_args()
    import numpy as np, torch, torchaudio as ta, librosa
    from chatterbox.tts import ChatterboxTTS
    from faster_whisper import WhisperModel
    lines = json.loads((ROOT / 'src/night/data/scripts.json').read_text())[a.video]['lines']
    if a.only: lines = [l for l in lines if l['id'] in a.only]
    k, n = map(int, a.shard.split('/')); lines = lines[k::n]
    model = ChatterboxTTS.from_pretrained(device='cpu'); wm = WhisperModel('small', device='cpu', compute_type='int8')
    out = ROOT / f'public/assets/audio/night/{a.video}'; tk = pathlib.Path(f'/tmp/night_takes/{a.video}'); out.mkdir(parents=True, exist_ok=True); tk.mkdir(parents=True, exist_ok=True)
    for l in lines:
        gen, hz_t, sw_t, wps_t, lift = TONES[l['tone']]
        best = None
        for t in range(1, a.takes + 1):
            torch.manual_seed(t * 7919 + sum(map(ord, a.video + l['id'])))
            y, _ = librosa.effects.trim(model.generate(l['text'], audio_prompt_path=str(REF), **gen).squeeze(0).numpy(), top_db=38)
            raw, sh, mp3 = tk / f"{l['id']}_{t}r.wav", tk / f"{l['id']}_{t}s.wav", tk / f"{l['id']}_{t}.mp3"
            ta.save(str(raw), torch.from_numpy(y).unsqueeze(0), model.sr); shift(raw, sh, lift)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(sh), '-ar', '44100', '-ac', '1', '-codec:a', 'libmp3lame', '-q:a', '1', str(mp3)], check=True)
            x = librosa.load(str(mp3), sr=16000)[0].astype(np.float32)
            ws = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)} for s in wm.transcribe(x, language='en', word_timestamps=True)[0] for w in s.words]
            if not ws: continue
            acc = SequenceMatcher(None, norm(l['text']), norm(' '.join(w['w'] for w in ws))).ratio()
            hz, sw = stats(sh); wps = len(l['text'].split()) / (ws[-1]['e'] - ws[0]['s'])
            cost = abs(12 * math.log2(hz / hz_t)) * 0.12 + abs(sw - sw_t) * 0.04 + abs(wps - wps_t) * 0.25 + (1 - acc) * 6
            print(f"{l['id']:4} {l['tone']:8} t{t} acc {acc:.2f} {hz:4.0f}Hz sw {sw:4.1f} {wps:.1f}w/s cost {cost:.2f} | {' '.join(w['w'] for w in ws)}", flush=True)
            if best is None or cost < best[0]: best = (cost, t, mp3, ws, len(y) / model.sr)
        subprocess.run(['cp', str(best[2]), str(out / f"{l['id']}.mp3")], check=True)
        (out / f"{l['id']}.json").write_text(json.dumps({'dur': round(best[4], 3), 'words': best[3]}))
        print(f"  -> {l['id']} take {best[1]} ({best[0]:.2f})", flush=True)
    print('DONE', flush=True)


if __name__ == '__main__':
    main()

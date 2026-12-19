"""Voice the step-explainer series with ONE calm narrator (Chatterbox, anchor voice prompt).

Every line uses public/assets/audio/voice_refs/narrator_calm.wav as the voice prompt and identical settings.
Per line: generate takes until one says every word (Whisper check) and sits within MAX_DRIFT semitones of the
anchor's pitch; keep the closest. Writes public/assets/audio/steps/<video>/<line>.mp3 and
src/steps/data/<video>.voice.json ({line: {dur, words: [{w, s, e}]}}) for the captions.
Usage: python scripts/steps_voices.py salon dental realestate designer [--only line ...]
"""
import argparse, json, math, pathlib, re, subprocess, tempfile
from difflib import SequenceMatcher

ROOT = pathlib.Path(__file__).resolve().parent.parent
REF = ROOT / 'public/assets/audio/voice_refs/narrator_calm.wav'
GEN = dict(exaggeration=0.4, cfg_weight=0.5, temperature=0.7)
TARGET_HZ = 119
MAX_DRIFT = 2.5
NUM = {'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'ten': '10', 'eleven': '11', 'twelve': '12', 'hundred': '100', 'thirty': '30'}


def norm(s):
    s = s.lower().replace('m-pesa', 'mpesa').replace('8:30', 'eight thirty').replace('a.m.', 'am').replace('p.m.', 'pm')
    s = re.sub(r'(\d)([a-z])', r'\1 \2', s)  # "11pm" -> "11 pm"
    s = s.replace("'s", ' is')
    ws = re.findall(r"[a-z0-9]+", s)
    return [NUM.get(w, w) for w in ws if w not in ('a', 'the', 'and')]


def median_hz(path):
    import numpy as np, parselmouth
    f = parselmouth.Sound(str(path)).to_pitch(0.01, 60, 400).selected_array['frequency']
    f = f[f > 0]
    return float(np.median(f)) if len(f) else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('videos', nargs='+')
    ap.add_argument('--only', nargs='*')
    ap.add_argument('--takes', type=int, default=3)
    ap.add_argument('--max-takes', type=int, default=6)
    ap.add_argument('--skip-done', action='store_true', help='keep lines already voiced')
    args = ap.parse_args()
    import numpy as np, torch, torchaudio as ta, librosa
    from chatterbox.tts import ChatterboxTTS
    from faster_whisper import WhisperModel
    model = ChatterboxTTS.from_pretrained(device='cpu')
    wm = WhisperModel('small', device='cpu', compute_type='int8')
    tmp = pathlib.Path(tempfile.mkdtemp())
    for vid in args.videos:
        data = json.loads((ROOT / f'src/steps/data/{vid}.json').read_text())
        vpath = ROOT / f'src/steps/data/{vid}.voice.json'
        voice = json.loads(vpath.read_text()) if vpath.exists() else {}
        outdir = ROOT / f'public/assets/audio/steps/{vid}'
        outdir.mkdir(parents=True, exist_ok=True)
        for line in data['lines']:
            lid = line['id']
            if args.only and lid not in args.only:
                continue
            if args.skip_done and lid in voice and (outdir / f'{lid}.mp3').exists():
                continue
            want = norm(line['text'])
            best, take = None, 0
            while take < args.takes or (take < args.max_takes and (best is None or best[0] < 0)):
                take += 1
                torch.manual_seed(1000 + take * 7919 + sum(map(ord, vid + lid)))
                w = model.generate(line['text'], audio_prompt_path=str(REF), **GEN)
                y, _ = librosa.effects.trim(w.squeeze(0).numpy(), top_db=40)
                raw = tmp / f'{vid}_{lid}_{take}.wav'
                ta.save(str(raw), torch.from_numpy(y).unsqueeze(0), model.sr)
                mp3 = tmp / f'{vid}_{lid}_{take}.mp3'
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '44100', '-ac', '1', '-codec:a', 'libmp3lame', '-q:a', '2', str(mp3)], check=True)
                a = np.array(librosa.load(str(mp3), sr=16000)[0], dtype=np.float32)
                segs = list(wm.transcribe(a, language='en', word_timestamps=True)[0])
                words = [{'w': x.word.strip(), 's': round(x.start, 3), 'e': round(x.end, 3)} for s in segs for x in s.words]
                acc = SequenceMatcher(None, want, norm(' '.join(x['w'] for x in words))).ratio()
                hz = median_hz(mp3)
                drift = 12 * math.log2(hz / TARGET_HZ) if hz else 99
                dur = len(y) / model.sr
                ok = acc >= 0.93 and abs(drift) <= MAX_DRIFT
                score = (1 if ok else -1) + acc - abs(drift) * 0.05
                print(f'{vid}/{lid:5} take {take}  words {acc:.2f}  {hz:4.0f}Hz ({drift:+.1f}st)  {dur:.2f}s  {"OK" if ok else "--"}  | {' '.join(x['w'] for x in words)}', flush=True)
                if best is None or score > best[0]:
                    best = (score, mp3, words, dur)
            score, mp3, words, dur = best
            subprocess.run(['cp', str(mp3), str(outdir / f'{lid}.mp3')], check=True)
            voice[lid] = {'dur': round(dur, 3), 'words': words}
            vpath.write_text(json.dumps(voice, indent=1, ensure_ascii=False))
            print(f'  -> {vid}/{lid} ({score:.2f})', flush=True)
    print('VOICES_DONE')


if __name__ == '__main__':
    main()

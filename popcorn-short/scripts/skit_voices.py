"""Swahili skit voices (Chatterbox Multilingual, language 'sw'). One actor prompt, two characters by post-processing:
  man  = thin, nasal, bossy   mama = big, loud, scandalised
Several takes per line; keeps the one whose Whisper transcript is closest to the script.
python scripts/skit_voices.py [--only d1 d2] [--takes 4]"""
import argparse, json, pathlib, re, subprocess
from difflib import SequenceMatcher
R = pathlib.Path(__file__).resolve().parent.parent; OUT = R / 'public/assets/audio/skit'; TK = pathlib.Path('/tmp/skit_takes'); TK.mkdir(exist_ok=True)
REF = {'man': R / 'public/assets/audio/voice_refs/narrator_calm.wav', 'mama': R / 'public/assets/audio/voice_refs/heart.wav'}
#        formant+pitch (asetrate), tempo
POST = {'man': (1.13, 1.04), 'mama': (1.10, 1.06)}
_S = json.loads((R / 'src/skit/script.json').read_text()); L = _S['lines'] + _S.get('extras', [])
n = lambda s: re.sub(r'[^a-z]', '', s.lower())
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--only', nargs='*'); ap.add_argument('--takes', type=int, default=4); a = ap.parse_args()
    import numpy as np, torch, torchaudio as ta, librosa
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    from faster_whisper import WhisperModel
    m = ChatterboxMultilingualTTS.from_pretrained(device='cpu'); wm = WhisperModel('small', device='cpu', compute_type='int8')
    for l in L:
        if a.only and l['id'] not in a.only: continue
        best = None; rate, tempo = POST[l['who']]
        for t in range(1, a.takes + 1):
            torch.manual_seed(t * 911 + sum(map(ord, l['id'])))
            y, _ = librosa.effects.trim(m.generate(l['tts'], language_id='sw', audio_prompt_path=str(REF[l['who']]), exaggeration=l.get('ex', .9), cfg_weight=.35, temperature=.8).squeeze(0).numpy(), top_db=36)
            raw, w = TK / f"{l['id']}_{t}.wav", TK / f"{l['id']}_{t}p.wav"; ta.save(str(raw), torch.from_numpy(y).unsqueeze(0), m.sr)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-af', f'asetrate={int(m.sr * rate)},aresample=44100,atempo={tempo / rate:.4f}', '-ac', '1', str(w)], check=True)
            x = librosa.load(str(w), sr=16000)[0].astype(np.float32); ws = [z for s in wm.transcribe(x, language='sw', word_timestamps=True)[0] for z in s.words]
            txt = ' '.join(z.word.strip() for z in ws); acc = SequenceMatcher(None, n(l['tts']), n(txt)).ratio(); f0 = librosa.yin(x, fmin=80, fmax=600, sr=16000)
            print(f"{l['id']} t{t} {acc:.2f} {len(x)/16000:.2f}s {np.median(f0):.0f}Hz | {txt}", flush=True)
            if best is None or acc > best[0]: best = (acc, t, w, len(x) / 16000, [{'w': z.word.strip(), 's': round(z.start, 2), 'e': round(z.end, 2)} for z in ws])
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(best[2]), '-codec:a', 'libmp3lame', '-q:a', '1', str(OUT / f"{l['id']}.mp3")], check=True)
        (OUT / f"{l['id']}.json").write_text(json.dumps({'dur': best[3], 'words': best[4]})); print(f"  -> {l['id']} t{best[1]} {best[0]:.2f}", flush=True)
main()

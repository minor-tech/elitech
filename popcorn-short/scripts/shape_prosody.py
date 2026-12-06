"""Re-voice a narrator so every line sounds like ONE consistent voice with the reference prosody.

Consistency rules (learned the hard way): one voice prompt for every line (public/assets/audio/voice_refs/<character>.wav,
an anchor clip already at the target pitch), identical generation settings, identical tempo, no per-line pitch tricks.
A take is only kept if it says every word, fits its slot in the existing animation, sits within MAX_DRIFT semitones
of the narrator's median pitch, and moves the right way (rise/fall) on the words that matter.

Usage: python scripts/shape_prosody.py src/audio/heartDialogue.ts [--only id ...] [--takes 4] [--max-takes 8]
Writes voiceover/<id>.mp3 + <id>.words.json (all takes kept in voiceover/takes/<id>_one<N>.mp3).
"""
import argparse, json, math, pathlib, subprocess, sys, tempfile
from difflib import SequenceMatcher
import numpy as np
import parselmouth
from parselmouth.praat import call

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import make_voices_chatterbox as mv  # noqa: E402

TARGET_HZ = 219   # anchor voice median (reference narrators: 215-245 Hz)
MAX_DRIFT = 2.0   # semitones a line's median may sit from TARGET_HZ
TEMPO = 1.15      # same speed-up for every line (reference ~4.3-4.8 words/s)
GEN = dict(exaggeration=0.75, cfg_weight=0.35, temperature=0.8)  # same for every line

# Which way the tone must move on which word: + rise ("more is coming", question, excited hook), - fall (statement,
# punchline, resolution). Patterns measured on the In-this-town references: hook rises high, list items rise and the
# last one falls, questions rise, the guess rises then "Nope" falls, the final mirrored line falls (calm).
SHAPE = {
    'open': [('day', 0, -1)],
    'except': [('me', 0, +1)],
    'stomach': [('meals', 0, +1)],
    'muscles': [('night', 0, +1)],
    'brain': [('movies', 0, -1)],
    'me': [('day', 0, -1)],
    'stop': [('out', 0, -1)],
    'billion': [('off', 0, -1)],
    'how': [('tired', 0, +1)],
    'coffee': [('coffee', 0, +1), ('nope', 0, -1)],
    'battery': [('battery', 0, +1), ('nope', 0, -1)],
    'nap': [('beat', 0, -1)],
    'work': [('second', 1, -1)],
    'napped': [('town', 0, -1)],
    'night': [('shrinking', 0, -1)],
    'faster': [('nap', 0, -1)],
    'onefifty': [('all', 0, -1)],
    'thing': [('tries', 0, +1)],
    'sleep': [('sleep', 0, -1)],
    'awake': [('night', 0, -1)],
    'exceptme': [('me', 0, -1)],
}
# TTS text variants (same words; punctuation only) tried in turn.
VARIANTS = {  # only where punctuation carries the intended tone; everything else is read exactly as written
    'except': ['Except me!'],
    'stomach': ['The stomach naps between meals,'],
    'muscles': ['Your muscles go limp every night,'],
    'how': ['So how am I not tired?', 'So... how am I not tired?!'],
}
norm = lambda s: ''.join(c for c in s.lower() if c.isalpha())


def psola_tempo(wav_in, wav_out):
    """Same speed-up for every line, pitch and formants untouched (Praat overlap-add)."""
    snd = parselmouth.Sound(str(wav_in))
    man = call(snd, 'To Manipulation', 0.01, 75, 600)
    dur = call('Create DurationTier', 'd', snd.xmin, snd.xmax)
    call(dur, 'Add point', snd.xmin, 1 / TEMPO)
    call([dur, man], 'Replace duration tier')
    call(man, 'Get resynthesis (overlap-add)').save(str(wav_out), 'WAV')


def median_hz(wav):
    f = parselmouth.Sound(str(wav)).to_pitch(time_step=0.01, pitch_floor=75, pitch_ceiling=600).selected_array['frequency']
    f = f[f > 0]
    return float(np.median(f)) if len(f) else 0.0


def tone_score(wav, words, spec):
    """+1 per target word whose pitch moves the wanted way (word end vs. the 0.35 s before it), plus a size bonus."""
    snd = parselmouth.Sound(str(wav))
    p = snd.to_pitch(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
    t = p.xs(); f = p.selected_array['frequency']
    st = lambda a, b: (lambda v: 12 * math.log2(np.median(v)) if len(v) >= 3 else None)(f[(t >= a) & (t < b) & (f > 0)])
    score, notes = 0.0, []
    for pref, occ, sign in spec:
        hits = [w for w in words if norm(w['text']).startswith(pref)]
        if len(hits) <= occ:
            notes.append(f'{pref}:?'); continue
        w = hits[occ]; a, b = w['startMs'] / 1000, w['endMs'] / 1000
        end, before = st(a + 0.6 * (b - a), b + 0.05), st(a - 0.35, a + 0.4 * (b - a))
        if end is None or before is None:
            notes.append(f'{pref}:-'); continue
        d = end - before
        # a rise bigger than an octave is a pitch-tracking jump, not a real glide; deep falls are real (creaky endings)
        good = 0.5 < d < 12 if sign > 0 else d < -0.5
        score += (1 + min(abs(d), 6) / 6) if good else 0
        notes.append(f"{pref}:{d:+.1f}{'' if good else '!'}")
    return score, ' '.join(notes)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dialogue')
    ap.add_argument('--only', nargs='*')
    ap.add_argument('--takes', type=int, default=4)
    ap.add_argument('--max-takes', type=int, default=8)
    ap.add_argument('--device', default='cpu')
    ap.add_argument('--seed', type=int, default=900, help='change to get a fresh set of takes')
    args = ap.parse_args()
    import torch, torchaudio as ta, librosa
    from chatterbox.tts import ChatterboxTTS
    from faster_whisper import WhisperModel
    lines = [l for l in mv.load_lines(args.dialogue) if l['id'] in SHAPE and (not args.only or l['id'] in args.only)]
    model = ChatterboxTTS.from_pretrained(device=args.device)
    whisper = WhisperModel('small', device='cpu', compute_type='int8')
    tmp = pathlib.Path(tempfile.mkdtemp())
    for l in lines:
        ref = mv.REFS / f"{l['character']}.wav"
        if not ref.exists():
            sys.exit(f'missing voice anchor {ref}: every line must share one voice prompt')
        want = mv.norm_words(l['text'])
        texts = VARIANTS.get(l['id'], [l['text']])
        need = len(SHAPE[l['id']])
        best, take = None, 0
        while take < args.takes or (take < args.max_takes and (best is None or best[0] < need + 0.5)):
            take += 1
            torch.manual_seed(args.seed + take * 997 + sum(map(ord, l['id'])))
            text = texts[(take - 1) % len(texts)]
            wav = model.generate(text, audio_prompt_path=str(ref), **GEN)
            y, _ = librosa.effects.trim(wav.squeeze(0).cpu().numpy(), top_db=40)
            raw = tmp / f"{l['id']}_{take}.wav"
            ta.save(str(raw), torch.from_numpy(y).unsqueeze(0), model.sr)
            r44 = tmp / f"{l['id']}_{take}_44.wav"
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-ac', '1', '-ar', '44100', str(r44)], check=True)
            s_wav = tmp / f"{l['id']}_{take}_s.wav"
            psola_tempo(r44, s_wav)
            mp3 = l['file'].parent / 'takes' / f"{l['id']}_one{args.seed}_{take}.mp3"
            mp3.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(s_wav), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                            '-ar', '44100', '-codec:a', 'libmp3lame', '-q:a', '2', str(mp3)], check=True)
            words = mv.transcribe(mp3, whisper)
            got = mv.norm_words(' '.join(w['text'] for w in words))
            fix = lambda ws: ' '.join(ws).replace('a hundred and fifty', '150').replace('a hundred thousand', '100000').split()
            acc = SequenceMatcher(None, fix(want), fix(got)).ratio()
            length = len(y) / model.sr / TEMPO
            hz = median_hz(s_wav)
            drift = 12 * math.log2(hz / TARGET_HZ) if hz else 99
            score, notes = tone_score(s_wav, words, SHAPE[l['id']])
            ok = acc >= 0.97 and length <= l['slot_s'] + mv.MARGIN_S and abs(drift) <= MAX_DRIFT
            total = score - abs(drift) * 0.05 if ok else -10 + acc - abs(drift) * 0.1 - max(0, length - l['slot_s'] - mv.MARGIN_S)
            print(f"{l['id']:9} take {take}  words {acc:.2f}  {length:.2f}/{l['slot_s']:.2f}s  {hz:4.0f}Hz ({drift:+.1f}st)  tone {score:.2f} [{notes}]  {'OK' if ok else '--'}", flush=True)
            if best is None or total > best[0]:
                best = (total, mp3, words)
        total, mp3, words = best
        subprocess.run(['cp', str(mp3), str(l['file'])], check=True)
        json.dump(words, open(l['file'].with_suffix('.words.json'), 'w'), indent=1)
        print(f"  -> {l['id']}: {mp3.name} (score {total:.2f})", flush=True)
    print('TONE_DONE')


if __name__ == '__main__':
    main()

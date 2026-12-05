"""Re-voice a narrator to match measured reference prosody (pitch level, swing, pace, rising/falling tones).

For every line: generate several Chatterbox takes (text variants push the intonation: "!" for an excited hook,
"?" for a real question, "," / "..." for a list item that should lift), post-process each take the usual way,
then lift pitch + widen swing + speed up with Praat PSOLA (formants kept, so no chipmunk), transcribe it, measure
the pitch movement on the words that matter, and keep the take that says every word right AND moves the right way.

Usage: python scripts/shape_prosody.py src/audio/heartDialogue.ts [--only id ...] [--takes 4] [--max-takes 7]
Writes voiceover/<id>.mp3 + <id>.words.json (all takes kept in voiceover/takes/<id>_tone<N>.mp3).
"""
import argparse, json, math, pathlib, subprocess, sys, tempfile
from difflib import SequenceMatcher
import numpy as np
import parselmouth
from parselmouth.praat import call

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import make_voices_chatterbox as mv  # noqa: E402

LIFT = 1.30    # narrator median 165 Hz -> ~215 Hz (reference narrators: 215-245 Hz)
SWING = 1.3    # wider pitch excursions (reference p10-p90: 15-26 semitones)
TEMPO = 1.06   # a touch faster (reference ~4.3-4.8 words/s, almost no dead air)

# Which way the tone must move on which word: + rise ("more is coming", question, excited hook), - fall (statement,
# punchline, resolution). Patterns measured on the In-this-town references: hook rises high, list items rise and the
# last one falls, questions rise, the guess rises then "Nope" falls, the final mirrored line falls (calm).
SHAPE = {
    'open': [('off', 0, -1)],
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
VARIANTS = {
    'except': ['Except me!', 'Except... me!'],
    'stomach': ['The stomach naps between meals,', 'The stomach naps between meals...'],
    'muscles': ['Your muscles go limp every night,', 'Your muscles go limp every night...'],
    'how': ['So how am I not tired?', 'So... how am I not tired?!'],
    'coffee': ["Everyone thinks I've got a secret. Coffee? Nope.", "Everyone thinks I've got a secret. Coffee?! Nope."],
    'battery': ['A battery? Nope.', 'A battery?! Nope.'],
    'thing': ['Then he did the one thing nobody in this town ever tries...', 'Then he did the one thing nobody in this town ever tries?'],
    'exceptme': ['Except me.', 'Except... me.'],
    'nap': ['I nap, between, every, beat.', 'I nap... between... every... beat.'],
}
norm = lambda s: ''.join(c for c in s.lower() if c.isalpha())


def psola(wav_in, wav_out):
    snd = parselmouth.Sound(str(wav_in))
    man = call(snd, 'To Manipulation', 0.01, 75, 600)
    pt = call(man, 'Extract pitch tier')
    pts = [(call(pt, 'Get time from index', i), call(pt, 'Get value at index', i)) for i in range(1, call(pt, 'Get number of points') + 1)]
    med = sorted(f for _, f in pts)[len(pts) // 2]
    new = call('Create PitchTier', 'new', snd.xmin, snd.xmax)
    for t, f in pts:
        call(new, 'Add point', t, med * LIFT * 2 ** (SWING * math.log2(f / med)))
    call([new, man], 'Replace pitch tier')
    dur = call('Create DurationTier', 'd', snd.xmin, snd.xmax)
    call(dur, 'Add point', snd.xmin, 1 / TEMPO)
    call([dur, man], 'Replace duration tier')
    call(man, 'Get resynthesis (overlap-add)').save(str(wav_out), 'WAV')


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
    ap.add_argument('--max-takes', type=int, default=7)
    ap.add_argument('--device', default='cpu')
    args = ap.parse_args()
    import torch, torchaudio as ta, librosa
    from chatterbox.tts import ChatterboxTTS
    from faster_whisper import WhisperModel
    lines = [l for l in mv.load_lines(args.dialogue) if l['id'] in SHAPE and (not args.only or l['id'] in args.only)]
    model = ChatterboxTTS.from_pretrained(device=args.device)
    whisper = WhisperModel('small', device='cpu', compute_type='int8')
    tmp = pathlib.Path(tempfile.mkdtemp())
    for l in lines:
        c = mv.CHARACTERS[l['character']]
        ref = mv.REFS / f"{l['character']}.wav"
        want = mv.norm_words(l['text'])
        texts = VARIANTS.get(l['id'], [l['text']])
        best, take = None, 0
        while take < args.takes or (take < args.max_takes and (best is None or best[0] < len(SHAPE[l['id']]) + 0.5)):
            take += 1
            torch.manual_seed(500 + take * 997 + sum(map(ord, l['id'])))
            text = texts[(take - 1) % len(texts)]
            wav = model.generate(text, audio_prompt_path=str(ref) if ref.exists() else None,
                                 exaggeration=min(1.0, c['exag'] + 0.15), cfg_weight=c['cfg'], temperature=mv.TEMPERATURE)
            y, _ = librosa.effects.trim(wav.squeeze(0).cpu().numpy(), top_db=45)
            raw = tmp / f"{l['id']}_{take}.wav"
            ta.save(str(raw), torch.from_numpy(y).unsqueeze(0), model.sr)
            base = tmp / f"{l['id']}_{take}_base.mp3"
            mv.post(raw, base, model.sr, c['fixed_pitch'], 1.0)
            b_wav, s_wav = tmp / f"{l['id']}_{take}_b.wav", tmp / f"{l['id']}_{take}_s.wav"
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(base), '-ac', '1', '-ar', '44100', str(b_wav)], check=True)
            psola(b_wav, s_wav)
            mp3 = l['file'].parent / 'takes' / f"{l['id']}_tone{take}.mp3"
            mp3.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(s_wav), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                            '-ar', '44100', '-codec:a', 'libmp3lame', '-q:a', '2', str(mp3)], check=True)
            words = mv.transcribe(mp3, whisper)
            acc = SequenceMatcher(None, want, mv.norm_words(' '.join(w['text'] for w in words))).ratio()
            score, notes = tone_score(s_wav, words, SHAPE[l['id']])
            total = score if acc >= 0.99 else -1 + acc
            print(f"{l['id']:9} take {take}  words {acc:.2f}  tone {score:.2f}  [{notes}]  \"{text}\"", flush=True)
            if best is None or total > best[0]:
                best = (total, mp3, words)
        total, mp3, words = best
        subprocess.run(['cp', str(mp3), str(l['file'])], check=True)
        json.dump(words, open(l['file'].with_suffix('.words.json'), 'w'), indent=1)
        print(f"  -> {l['id']}: {mp3.name} (score {total:.2f})", flush=True)
    print('TONE_DONE')


if __name__ == '__main__':
    main()

"""Caption words = the SCRIPT's words (correct spelling: "knotless", "M-Pesa", "11 PM"), timed from Whisper.

Whisper hears the right sounds but writes "not -less", "M -Pesa", "p .m.". This maps every script word onto the
Whisper timing by aligning the two letter streams, and stores it as "cap" in src/steps/data/<id>.voice.json.
Usage: python3 scripts/steps_captions.py salon dental realestate designer
"""
import json, pathlib, re, sys
from difflib import SequenceMatcher

ROOT = pathlib.Path(__file__).resolve().parent.parent
NUM = {'eleven': '11', 'ten': '10', 'eight': '8', 'thirty': '30', 'six': '6', 'three': '3', 'two': '2', 'one': '1', 'hundred': '100'}


def letters(w):
    w = w.lower()
    return NUM.get(re.sub(r'[^a-z]', '', w), re.sub(r'[^a-z0-9]', '', w))


def align(script, words):
    sw = script.split()
    # character streams with an owner index per character
    a, aown = '', []
    for i, w in enumerate(sw):
        t = letters(w)
        a += t
        aown += [i] * len(t)
    b, bown = '', []
    for j, w in enumerate(words):
        t = letters(w['w'])
        b += t
        bown += [j] * len(t)
    amap = {}
    for blk in SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            amap.setdefault(aown[blk.a + k], []).append(bown[blk.b + k])
    out = []
    for i, w in enumerate(sw):
        js = amap.get(i)
        if js:
            s, e = words[min(js)]['s'], words[max(js)]['e']
        else:  # unmatched: sit right after the previous word
            s = out[-1]['e'] if out else (words[0]['s'] if words else 0)
            e = s + 0.25
        out.append({'w': w, 's': round(s, 3), 'e': round(max(e, s + 0.08), 3)})
    for k in range(1, len(out)):  # keep monotonic
        out[k]['s'] = max(out[k]['s'], out[k - 1]['s'])
    return out


for vid in sys.argv[1:]:
    data = json.loads((ROOT / f'src/steps/data/{vid}.json').read_text())
    vp = ROOT / f'src/steps/data/{vid}.voice.json'
    voice = json.loads(vp.read_text())
    for line in data['lines']:
        v = voice.get(line['id'])
        if v:
            v['cap'] = align(line['text'], v['words'])
    vp.write_text(json.dumps(voice, indent=1, ensure_ascii=False))
    print(vid, 'captions:', sum(1 for l in data['lines'] if 'cap' in voice.get(l['id'], {})), 'lines')

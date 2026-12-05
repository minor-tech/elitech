// Heart-short timeline. Mirrors blender/htl.py + the B dict in blender/anim_heart.py so picture, overlays and sound stay frame-locked.
import {TOTAL_FRAMES, dialogue} from '../audio/heartDialogue';
import timings from '../audio/heartTimings.json';

export type TL = Record<string, {durationFrames: number; words: {text: string; frame: number}[]; voicedTo: number}>;
export const T = timings as unknown as TL;
const line = (id: string) => {
  const l = dialogue.find((x) => x.id === id);
  if (!l) throw new Error('no line ' + id);
  return l;
};
export const F0 = (id: string) => line(id).fromFrame;
export const F1 = (id: string) => line(id).toFrame;
export const word = (id: string, w: string, def = 0.5) => {
  for (const x of T[id]?.words ?? []) if (x.text.toLowerCase().replace(/[^a-z]/g, '').startsWith(w.toLowerCase())) return F0(id) + x.frame;
  return Math.floor(F0(id) + def * (F1(id) - F0(id)));
};

export const SHOTS: [string, number][] = [
  ['hero', 0],
  ['heroclose', F0('except') - 2],
  ['stomach', F0('stomach') - 6],
  ['muscles', F0('muscles') - 4],
  ['cinema', F0('brain') - 4],
  ['counter', F0('me') - 6],
  ['lights', F0('stop') - 2],
  ['close', F0('billion') - 8],
  ['wink', F0('how') - 2],
  ['fake', F0('coffee') - 6],
  ['fake2', F0('battery') - 4],
  ['nap', F0('nap') - 6],
  ['napside', F0('work') - 4],
  ['napwide', F0('napped') - 2],
  ['night', F0('night') - 10],
  ['nightclose', F0('faster') - 6],
  ['frantic', F0('onefifty') - 2],
  ['sky', F0('thing') - 6],
  ['king', F0('sleep') - 4],
  ['party', F0('awake') - 12],
  ['end', F0('exceptme') - 2],
];
export const CUTS = SHOTS.slice(1).map(([, s]) => s);
export const shotAt = (f: number) => {
  let n = SHOTS[0][0];
  for (const [name, s] of SHOTS) if (f >= s) n = name;
  return n;
};
export const shotRange = (name: string): [number, number] => {
  const i = SHOTS.findIndex(([n]) => n === name);
  return [SHOTS[i][1], i + 1 < SHOTS.length ? SHOTS[i + 1][1] : TOTAL_FRAMES];
};

const FAST0 = F0('faster') - 6;
const FAST1 = F0('onefifty') + 10;
const SLEEP = word('sleep', 'sleep', 0.6);
export const bpm = (f: number) => {
  if (f < FAST0) return 75;
  if (f < FAST1) return 75 + 75 * Math.min(1, (f - FAST0) / (FAST1 - FAST0));
  if (f < SLEEP) return 150;
  return 150 - 95 * Math.min(1, (f - SLEEP) / 40);
};
/** frames where a new beat starts (lub at +1, dub at +6, matching htl.beat). */
export const BEATS: number[] = [];
{
  let acc = 0;
  for (let k = 0; k < TOTAL_FRAMES; k++) {
    const prev = acc;
    acc += bpm(k) / 1800;
    if (Math.floor(acc) > Math.floor(prev)) BEATS.push(k + 1);
  }
}
export const phaseAt = (f: number) => {
  let acc = 0;
  for (let k = 0; k < f; k++) acc += bpm(k) / 1800;
  return acc % 1;
};

export const B = {
  total: TOTAL_FRAMES,
  lightsout: word('stop', 'lights', 0.75),
  cupin: word('coffee', 'coffee', 0.6) - 8,
  cupout: word('coffee', 'nope', 0.85),
  batin: F0('battery') - 6,
  batout: word('battery', 'nope', 0.7),
  wink: word('how', 'tired', 0.7),
  jaw: word('napped', 'more', 0.4),
  can0: F0('night') + 6,
  can1: F0('night') + 18,
  can2: F0('night') + 30,
  grow: SLEEP,
  offs: [F0('thing'), F1('thing')] as [number, number],
  end: F0('exceptme'),
};

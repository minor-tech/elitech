import React from 'react';
import {AbsoluteFill, Html5Audio, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {HEIGHT, WIDTH, clamp} from '../theme';
import {L, dialogue} from '../audio/matatuDialogue';
import timings from '../audio/matatuTimings.json';
import {CAPTION_FONT, X} from '../enamelv3/style';
import {B, CUTS, MatatuScene, shotAt} from './Scene';

type TL = Record<string, {durationFrames: number; words: {text: string; frame: number}[]; voicedTo: number}>;
const T = timings as unknown as TL;
export const MATATU_FRAMES = B.total;

// ---------------------------------------------------------------- semantic captions
const WEAK = new Set(['A', 'AN', 'OR', 'IT', 'OF', 'TO', 'ON', 'IN', 'MY', 'THE', 'AND', 'FOR', 'IS', 'I', "I'M", "IT'S", "WE'RE", 'YOU', "YOU'RE", 'ARE', 'US', 'ME', 'JUST', 'ONE', 'CAN', "CAN'T", 'NOW', 'WHY']);
const STRESS = new Set(['TOILET', 'WHERE', 'MIDNIGHT', 'HOLD', 'OUT', 'MATATU', 'OPEN', 'PUSHING', 'SHAKING', 'NOTHING', 'GAS', 'SOLID', 'MINUTE', 'WALK', 'WAIT', 'WAVE', 'POTHOLE', 'NEVER', 'STOP', 'NOW']);
type W = {text: string; start: number; end: number; stress: boolean};
const bare = (s: string) => s.replace(/[^A-Z']/g, '');
const WORDS: W[] = dialogue.flatMap((l) => {
  const t = T[l.id];
  if (!t) return [];
  const lineEnd = Math.min(l.toFrame, l.fromFrame + t.voicedTo + 10);
  const raw = t.words.map((w, i) => ({text: w.text.replace(/^\.+/, '').toUpperCase(), start: l.fromFrame + w.frame, end: i < t.words.length - 1 ? l.fromFrame + t.words[i + 1].frame : lineEnd}));
  const out: W[] = [];
  let carry: {text: string; start: number} | null = null;
  for (let i = 0; i < raw.length; i++) {
    const r = raw[i];
    const text: string = carry ? `${carry.text} ${r.text}` : r.text;
    const start: number = carry ? carry.start : r.start;
    carry = null;
    const endsSentence = /[.!?,]$/.test(r.text);
    if (WEAK.has(bare(r.text)) && !endsSentence && i < raw.length - 1) {
      carry = {text, start};
      continue;
    }
    out.push({text, start, end: r.end, stress: text.split(' ').some((x: string) => STRESS.has(bare(x)))});
  }
  if (carry) out.push({...carry, end: raw[raw.length - 1].end, stress: false});
  return out;
});
export const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const w = WORDS.find((x) => f >= x.start && f < x.end);
  if (!w || f >= B.end) return null;
  const t = f - w.start;
  const pop = w.stress ? interpolate(t, [0, 3, 6], [1.25, 1.06, 1], clamp) : interpolate(t, [0, 2, 4], [0.85, 1.05, 1], clamp);
  const base = w.stress ? 132 : 110;
  const size = w.text.length > 9 ? Math.max(78, base - (w.text.length - 9) * 7) : base;
  const body = shotAt(f) === 'body';
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 40, right: 40, top: body ? 1620 : 1600, transform: `translateY(-50%) scale(${pop}) skewX(-6deg)`, textAlign: 'center', fontFamily: CAPTION_FONT, fontSize: size, lineHeight: 1.05, letterSpacing: 2, color: w.stress ? X.gold : X.white, WebkitTextStroke: `16px ${X.ink}`, paintOrder: 'stroke fill', textShadow: '0 8px 0 rgba(0,0,0,0.35)'}}>
        {w.text}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- sound: every cue has a cause on screen
const a = (n: string) => `assets/audio/lib/${n}.mp3`;
const CUES: {file: string; at: number; vol: number}[] = [
  ...B.slaps.map((s, i) => ({file: a(i ? 'roof_slap2' : 'roof_slap1'), at: s, vol: 0.9})), // conductor slaps the roof
  ...B.knocks.map((k, i) => ({file: a(i % 2 ? 'knock2' : 'knock1'), at: k, vol: 0.75})), // the mob bangs on the door
  {file: a('metal_slam'), at: B.hit1, vol: 1}, // pothole 1: van body
  {file: a('bodies_land'), at: B.hit1 + 2, vol: 0.8},
  {file: a('push'), at: B.body2, vol: 0.9}, // ...inside, the mob slams the door
  {file: a('squish2'), at: B.body2 + 2, vol: 0.6},
  {file: a('squeak'), at: L('gas').from - 4, vol: 0.4}, // tiny one sneaks up
  {file: a('scrub'), at: B.scan[0], vol: 0.35}, // scanner beam
  {file: a('alert'), at: B.stamp, vol: 0.6}, // SOLID stamp
  {file: a('roof_slap1'), at: L('walk').from - 2, vol: 0.8},
  {file: a('bubble1'), at: B.calm[0] + 6, vol: 0.4}, // the wave settles
  {file: a('horn'), at: L('holdon').from - 10, vol: 0.6},
  {file: a('swish'), at: B.jump, vol: 0.6},
  {file: a('metal_slam'), at: B.land, vol: 1}, // pothole 2: the landing
  {file: a('bodies_land'), at: B.land + 1, vol: 0.9},
  {file: a('push'), at: B.body5, vol: 1},
  {file: a('door_creak'), at: B.burst - 10, vol: 0.8},
  {file: a('door_burst'), at: B.burst, vol: 1},
  {file: a('splash_juice'), at: B.burst + 2, vol: 0.7},
  {file: a('scratch'), at: B.cabin5, vol: 1}, // music dies; silence is the joke
  {file: a('roof_slap2'), at: L('sasa').from - 2, vol: 0.9},
  {file: a('boing'), at: B.end + 4, vol: 0.4},
];

// music + road: loud in the cabin, muffled (quiet) inside the body; dead after the scratch
const cabinVol = (fr: number) => (shotAt(fr) === 'cabin' ? 1 : 0.35);

/** "Why You Should NEVER Board a Matatu Needing the Toilet" (~45 s). */
export const MatatuShort: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: '#1B1430'}}>
    <AbsoluteFill>
      <svg width={WIDTH} height={HEIGHT} viewBox={`0 0 ${WIDTH} ${HEIGHT}`}>
        <MatatuScene />
      </svg>
    </AbsoluteFill>
    <MatatuSound />
    <Captions />
  </AbsoluteFill>
);

/** All of the matatu short's sound: music, road, voices, effects, whips (shared by the 2D and 3D versions). */
export const MatatuSound: React.FC = () => (
  <>
    <Sequence name="matatu music" durationInFrames={B.cabin5} layout="none">
      <Html5Audio src={staticFile(a('music_matatu'))} volume={(fr) => (fr >= B.musicUp && fr < B.body4 ? 0.3 : 0.2) * cabinVol(fr)} />
    </Sequence>
    <Sequence name="road" durationInFrames={B.cabin5} layout="none">
      <Html5Audio src={staticFile(a('road_bed'))} loop volume={(fr) => 0.22 * cabinVol(fr)} />
    </Sequence>
    <Sequence name="road (after)" from={B.cabin5 + 30} layout="none">
      <Html5Audio src={staticFile(a('road_bed'))} loop volume={0.12} />
    </Sequence>
    {dialogue.map((l) => (
      <Sequence key={l.id} name={`VO ${l.id}`} from={l.fromFrame} durationInFrames={Math.max(1, (T[l.id]?.durationFrames ?? 1) + 2)} layout="none">
        <Html5Audio src={staticFile(l.voiceFile)} />
      </Sequence>
    ))}
    {CUES.map((c, i) => (
      <Sequence key={i} name={`SFX ${c.file.split('/').pop()}`} from={Math.max(0, c.at)} layout="none">
        <Html5Audio src={staticFile(c.file)} volume={c.vol} />
      </Sequence>
    ))}
    {CUTS.map((c, i) => (
      <Sequence key={`w${i}`} name="whip" from={c} layout="none">
        <Html5Audio src={staticFile(a('swish'))} volume={0.35} />
      </Sequence>
    ))}
  </>
);

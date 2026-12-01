import React from 'react';
import {AbsoluteFill, Html5Audio, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {HEIGHT, WIDTH, clamp} from '../theme';
import {dialogue} from '../audio/lemonDialogue';
import timings from '../audio/lemonTimings.json';
import {CAPTION_FONT, X} from '../enamelv3/style';
import {B, Lemon, LemonScene, Toothbrush} from './Scene';
import {ShadeDefs, XTooth} from '../enamelv3/XTooth';
import {Cavity} from '../enamelv3/Backdrop';
import {SoftShadeDefs} from '../gap/Props';

type TL = Record<string, {durationFrames: number; words: {text: string; frame: number}[]; voicedTo: number}>;
const T = timings as unknown as TL;
export const LEMON_FRAMES = B.total;

// ---------------------------------------------------------------- semantic captions: weak words ride with their phrase; yellow = stressed
const WEAK = new Set(['A', 'AN', 'OR', 'IT', 'OF', 'TO', 'ON', 'IN', 'MY', 'THE', 'AND', 'FOR', 'IS', 'I', "I'LL", "IT'S", 'YOU', 'ME', 'WITH', 'JUST', 'NOT', 'GIVE', 'BACK', 'THAT']);
const STRESS = new Set(['SOUR', 'FIRST', 'YOU', 'ACID', 'ALERT', 'SOFT', 'RELAX', 'BRUSH', 'STOP', 'YET', 'SCRUB', 'AWAY', 'THIRTY', 'HARDEN', 'RINSE', 'WATER', 'WAIT', 'MINUTES', 'THEN', 'ANOTHER', 'LEMON']);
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

const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const w = WORDS.find((x) => f >= x.start && f < x.end);
  if (!w || f >= B.end) return null;
  const inBrain = f >= B.stopHQ && f < B.freeze;
  const t = f - w.start;
  const pop = w.stress ? interpolate(t, [0, 3, 6], [1.25, 1.06, 1], clamp) : interpolate(t, [0, 2, 4], [0.85, 1.05, 1], clamp);
  const base = w.stress ? 140 : 116;
  const size = w.text.length > 9 ? Math.max(80, base - (w.text.length - 9) * 8) : base;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 40, right: 40, top: inBrain ? 1640 : 1560, transform: `translateY(-50%) scale(${pop}) skewX(-6deg)`, textAlign: 'center', fontFamily: CAPTION_FONT, fontSize: size, lineHeight: 1.05, letterSpacing: 2, color: w.stress ? X.gold : X.white, WebkitTextStroke: `16px ${X.ink}`, paintOrder: 'stroke fill', textShadow: '0 8px 0 rgba(0,0,0,0.35)'}}>
        {w.text}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- sound: bed / foley / emotion (see SCRIPT-lemon.md)
const a = (n: string) => `assets/audio/lib/${n}.mp3`;
const CUES: {file: string; at: number; vol: number}[] = [
  // foley: every cue is caused by something on screen
  {file: a('bubble1'), at: B.drip + 24, vol: 0.6}, // drip lands
  {file: a('swish'), at: B.tongue, vol: 0.5},
  {file: a('squish1'), at: B.lick, vol: 0.9}, // lemon touches the tongue
  ...B.shoves.map((s, i) => ({file: a('shove'), at: s, vol: 0.7})),
  {file: a('squeak'), at: B.shoves[1] + 1, vol: 0.5},
  {file: a('squeak'), at: B.shoves[3] + 1, vol: 0.5},
  {file: a('squish2'), at: B.squeeze + 6, vol: 1}, // the squeeze
  {file: a('splash_juice'), at: B.wave[0] + 4, vol: 0.85}, // juice wave hits the teeth
  {file: a('bubble2'), at: B.wave[0] + 16, vol: 0.5},
  {file: a('alert'), at: B.needle[1] - 2, vol: 0.6}, // needle lands in the red
  {file: a('draw'), at: B.draw + 2, vol: 0.8}, // brush drawn like a sword
  {file: a('swish'), at: B.glint - 4, vol: 0.5},
  {file: a('button'), at: B.slam, vol: 1}, // STOP button
  {file: a('scratch'), at: B.slam + 1, vol: 0.9}, // ... and the music dies
  ...B.strokes.map((s) => ({file: a('scrub'), at: s, vol: 0.7})), // brush strokes on soft enamel
  {file: a('splash_saliva'), at: B.saliva + 4, vol: 0.9}, // saliva arrives
  {file: a('rinse'), at: B.rinse + 4, vol: 0.9},
  ...[0, 6, 12, 18, 24].map((d) => ({file: a('tick'), at: B.wait + 4 + d, vol: 0.9})),
  {file: a('success'), at: B.brushStep + 12, vol: 0.7},
  {file: a('boing'), at: B.end + 2, vol: 0.5},
];

/** "Stop Brushing After Lemons!" (~40 s). */
export const LemonShort: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: X.bgDark}}>
    <AbsoluteFill>
      <svg width={WIDTH} height={HEIGHT} viewBox={`0 0 ${WIDTH} ${HEIGHT}`}>
        <LemonScene />
      </svg>
    </AbsoluteFill>
    {/* emotion: the villain's horror cue opens and returns at the end */}
    <Sequence name="horror (open)" durationInFrames={B.tongue + 30} layout="none">
      <Html5Audio src={staticFile(a('music_horror'))} volume={(fr) => 0.45 * Math.min(1, (B.tongue + 30 - fr) / 12)} />
    </Sequence>
    <Sequence name="horror (return)" from={B.again + 20} layout="none">
      <Html5Audio src={staticFile(a('music_horror'))} volume={0.4} />
    </Sequence>
    {/* music bed: Easy Lemon, cut dead by STOP, back with saliva */}
    <Sequence name="music" from={B.tongue + 20} durationInFrames={B.slam + 1 - (B.tongue + 20)} layout="none">
      <Html5Audio src={staticFile(a('music_lemon'))} volume={(fr) => 0.2 * Math.min(1, fr / 15)} />
    </Sequence>
    <Sequence name="music (back)" from={B.saliva + 4} durationInFrames={B.again + 20 - (B.saliva + 4)} layout="none">
      <Html5Audio src={staticFile(a('music_lemon'))} startFrom={600} volume={(fr) => 0.2 * Math.min(1, fr / 10) * Math.min(1, (B.again + 20 - B.saliva - 4 - fr) / 15)} />
    </Sequence>
    {/* beds: wet mouth air; fizz while the acid works; machine hum in the brain room */}
    <Sequence name="mouth bed" durationInFrames={B.slam} layout="none">
      <Html5Audio src={staticFile(a('mouth_bed'))} loop volume={0.08} />
    </Sequence>
    <Sequence name="fizz bed" from={B.wave[0] + 10} durationInFrames={B.draw - B.wave[0] - 10} layout="none">
      <Html5Audio src={staticFile(a('fizz_bed'))} loop volume={0.25} />
    </Sequence>
    <Sequence name="brain bed" from={B.stopHQ} durationInFrames={B.slam - B.stopHQ} layout="none">
      <Html5Audio src={staticFile(a('brain_bed'))} volume={0.2} />
    </Sequence>
    <Sequence name="mouth bed (back)" from={B.saliva} layout="none">
      <Html5Audio src={staticFile(a('mouth_bed'))} loop volume={0.08} />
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
    <Captions />
  </AbsoluteFill>
);

// ---------------------------------------------------------------- thumbnail
export const LemonThumb: React.FC = () => {
  const LG = 1320;
  const k = 1.7;
  return (
    <AbsoluteFill style={{backgroundColor: X.bgDark}}>
      <svg width={WIDTH} height={HEIGHT} viewBox={`0 0 ${WIDTH} ${HEIGHT}`}>
        <ShadeDefs />
        <SoftShadeDefs />
        <Cavity />
        <path d="M 560 -100 L 900 -100 L 1100 1300 L 380 1300 Z" fill="#FFF3B0" opacity={0.16} />
        <rect x={-60} y={LG + 70} width={1200} height={700} fill={X.bone} stroke={X.line} strokeWidth={6} />
        <XTooth left={330 - 200 * k} top={LG - 320 * k} scale={k} shade pulp={false} erosion={0.45} eyes="wide" brows="worried" mouth="yell" arms="flex" sweat={3} look={[18, -20]} frame={4} />
        <rect x={-60} y={LG} width={1200} height={110} fill={X.gum} stroke={X.line} strokeWidth={6} />
        <Lemon x={760} y={760} s={1.12} f={0} />
        {/* the brush, crossed out */}
        <Toothbrush x={720} y={1170} rot={-30} s={1.0} />
        <g transform="translate(720 1120)">
          <circle r={170} fill="none" stroke="#E8202A" strokeWidth={30} />
          <line x1={-120} y1={-120} x2={120} y2={120} stroke="#E8202A" strokeWidth={30} strokeLinecap="round" />
        </g>
        <g transform="translate(540 250)">
          <rect x={-470} y={-120} width={940} height={240} rx={30} fill="#FFFFFF" stroke={X.ink} strokeWidth={10} />
          <rect x={-470} y={-120} width={940} height={64} rx={30} fill={X.red} stroke={X.ink} strokeWidth={10} />
          <text x={-180} y={50} textAnchor="end" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={112} fill="#FFFFFF" stroke={X.ink} strokeWidth={18} paintOrder="stroke">
            STOP
          </text>
          <text x={-150} y={50} textAnchor="start" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={112} fill={X.gold} stroke={X.ink} strokeWidth={18} paintOrder="stroke">
            BRUSHING?!
          </text>
        </g>
      </svg>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1690, transform: 'translateY(-50%) skewX(-6deg)', textAlign: 'center', fontFamily: CAPTION_FONT, fontSize: 180, color: X.gold, WebkitTextStroke: `18px ${X.ink}`, paintOrder: 'stroke fill'}}>
        SOUR!
      </div>
    </AbsoluteFill>
  );
};

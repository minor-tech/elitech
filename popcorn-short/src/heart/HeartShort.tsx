import React from 'react';
import {AbsoluteFill, Html5Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {FPS, HEIGHT, SPRING, WIDTH, clamp} from '../theme';
import {CAPTION_FONT} from '../enamelv3/style';
import {dialogue} from '../audio/heartDialogue';
import {B, BEATS, CUTS, F0, F1, T, bpm, phaseAt, shotAt, shotRange, word} from './beats';

export const HEART_FRAMES = B.total;
const INK = '#1E1433';
const K = {red: '#FF3B5C', gold: '#FFD23F', blue: '#3FA9FF', green: '#38D27A', white: '#FFFFFF', purple: '#7B4DFF'};
const sp = (f: number, at: number, cfg = SPRING) => spring({frame: f - at, fps: FPS, config: cfg});
const pop = (f: number, at: number) => sp(f, at, {mass: 1, damping: 9});

const srcFrame = (f: number) => (f % 2 === 0 || shotAt(f - 1) !== shotAt(f) ? f : f - 1);
const pad = (n: number) => String(n).padStart(4, '0');
const delayOf = (id: string) => dialogue.find((x) => x.id === id)?.delay ?? 0;
const endCard = F0('exceptme') + delayOf('exceptme') + (T.exceptme?.voicedTo ?? 30) + 8;

// ---------------------------------------------------------------- picture
const Picture: React.FC = () => {
  const f = useCurrentFrame();
  const whipAt = CUTS.find((w) => f >= w && f < w + 4);
  const whip = whipAt === undefined ? 0 : (1 - (f - whipAt) / 4) ** 2 * 900 * (CUTS.indexOf(whipAt) % 2 ? 1 : -1);
  return (
    <AbsoluteFill style={{transform: `translateX(${whip}px)`}}>
      <Img src={staticFile(`assets/heart3d/f${pad(srcFrame(f))}.jpg`)} style={{width: WIDTH, height: HEIGHT}} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- graphic helpers
const Txt: React.FC<{t: string; x: number; y: number; size: number; color: string; s?: number; stroke?: number; rot?: number}> = ({t, x, y, size, color, s = 1, stroke = 16, rot = 0}) =>
  s <= 0.01 ? null : (
    <text transform={`translate(${x} ${y}) scale(${s}) rotate(${rot})`} textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={size} fill={color} stroke={INK} strokeWidth={stroke} paintOrder="stroke" letterSpacing={2}>
      {t}
    </text>
  );
const Card: React.FC<{x: number; y: number; w: number; h: number; s: number; fill?: string; rot?: number; children?: React.ReactNode}> = ({x, y, w, h, s, fill = K.white, rot = 0, children}) =>
  s <= 0.01 ? null : (
    <g transform={`translate(${x} ${y}) scale(${s}) rotate(${rot})`}>
      <rect x={-w / 2} y={-h / 2 + 12} width={w} height={h} rx={34} fill={INK} opacity={0.35} />
      <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={34} fill={fill} stroke={INK} strokeWidth={10} />
      {children}
    </g>
  );
const inOut = (f: number, a: number, b: number) => Math.min(pop(f, a), interpolate(f, [b - 6, b], [1, 0], clamp));
const fmt = (n: number) => Math.round(n).toLocaleString('en-US');

/** "STOMACH — DAY OFF ✓" tag */
const OffTag: React.FC<{f: number; who: string; color: string; a: number; b: number}> = ({f, who, color, a, b}) => {
  const s = inOut(f, a, b);
  return (
    <Card x={540} y={250} w={760} h={150} s={s} rot={-3}>
      <rect x={-380} y={-75} width={300} height={150} rx={34} fill={color} stroke={INK} strokeWidth={10} />
      <Txt t={who} x={-230} y={6} size={54} color={K.white} stroke={10} />
      <Txt t="DAY OFF" x={95} y={6} size={70} color={INK} stroke={0} />
      <g transform={`translate(300 0) scale(${pop(f, a + 8)})`}>
        <circle r={46} fill={K.green} stroke={INK} strokeWidth={8} />
        <path d="M -20 0 L -5 16 L 22 -16" fill="none" stroke={K.white} strokeWidth={12} strokeLinecap="round" strokeLinejoin="round" />
      </g>
    </Card>
  );
};

/** "COFFEE?" card that gets a big red X */
const Nope: React.FC<{f: number; t: string; a: number; x: number; b: number}> = ({f, t, a, x, b}) => {
  const s = inOut(f, a, b);
  const xs = f >= x ? pop(f, x) : 0;
  return (
    <Card x={500} y={260} w={620} h={170} s={s} rot={3}>
      <Txt t={t} x={-40} y={8} size={96} color={K.gold} />
      {xs > 0 && (
        <g transform={`translate(300 -10) scale(${xs * 0.5}) rotate(-8)`}>
          <path d="M -150 -110 L 150 110 M 150 -110 L -150 110" stroke={INK} strokeWidth={60} strokeLinecap="round" />
          <path d="M -150 -110 L 150 110 M 150 -110 L -150 110" stroke={K.red} strokeWidth={38} strokeLinecap="round" />
        </g>
      )}
    </Card>
  );
};

/** WORK | NAP bar: the beat cycle. Nap width = 60/bpm - 0.3 s. A playhead sweeps each beat. */
const NapBar: React.FC<{f: number; a: number; b: number; y?: number}> = ({f, a, b, y = 300}) => {
  const s = inOut(f, a, b);
  const period = 60 / bpm(f);
  const work = 0.3;
  const nap = Math.max(0.02, period - work);
  const W = 860;
  const px = 1.08 * W / 0.85; // px per second (0.85 s fits at 70 bpm)
  const ww = work * px;
  const nw = Math.min(W - ww, nap * px);
  const x0 = -W / 2;
  const ph = phaseAt(f);
  return (
    <g transform={`translate(540 ${y}) scale(${s})`}>
      <rect x={x0 - 20} y={-120} width={W + 40} height={250} rx={34} fill={INK} opacity={0.35} transform="translate(0 12)" />
      <rect x={x0 - 20} y={-120} width={W + 40} height={250} rx={34} fill={K.white} stroke={INK} strokeWidth={10} />
      <rect x={x0} y={-40} width={ww} height={110} rx={20} fill={K.red} stroke={INK} strokeWidth={8} />
      <rect x={x0 + ww + 8} y={-40} width={Math.max(0, nw - 8)} height={110} rx={20} fill={K.blue} stroke={INK} strokeWidth={8} />
      <Txt t="WORK" x={x0 + ww / 2} y={-80} size={44} color={K.red} stroke={8} />
      {nw > 120 && <Txt t="NAP" x={x0 + ww + nw / 2} y={-80} size={44} color={K.blue} stroke={8} />}
      <Txt t={`${work.toFixed(1)}s`} x={x0 + ww / 2} y={17} size={42} color={K.white} stroke={8} />
      {nw > 120 && <Txt t={`${nap.toFixed(1)}s`} x={x0 + ww + nw / 2} y={17} size={42} color={K.white} stroke={8} />}
      <rect x={x0 + ph * (ww + nw) - 5} y={-52} width={10} height={134} rx={5} fill={INK} />
    </g>
  );
};

/** BPM speedometer (60..160) */
const Gauge: React.FC<{f: number; a: number; b: number; x?: number; y?: number}> = ({f, a, b, x = 540, y = 330}) => {
  const s = inOut(f, a, b);
  const v = bpm(f);
  const ang = (val: number) => Math.PI * (1 - (val - 50) / 110);
  const arc = (v0: number, v1: number, r: number) => {
    const p = (vv: number) => `${r * Math.cos(ang(vv))} ${-r * Math.sin(ang(vv))}`;
    return `M ${p(v0)} A ${r} ${r} 0 0 1 ${p(v1)}`;
  };
  const shake = v > 140 ? Math.sin(f * 2.3) * 2 : 0;
  const na = ang(v) + shake * 0.01;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d="M -300 40 A 300 300 0 0 1 300 40 Z" transform="translate(0 12)" fill={INK} opacity={0.35} />
      <path d="M -300 40 A 300 300 0 0 1 300 40 Z" fill={K.white} stroke={INK} strokeWidth={10} />
      <path d={arc(52, 90, 240)} stroke={K.green} strokeWidth={46} fill="none" />
      <path d={arc(90, 125, 240)} stroke={K.gold} strokeWidth={46} fill="none" />
      <path d={arc(125, 158, 240)} stroke={K.red} strokeWidth={46} fill="none" />
      <line x1={0} y1={0} x2={215 * Math.cos(na)} y2={-215 * Math.sin(na)} stroke={INK} strokeWidth={18} strokeLinecap="round" />
      <circle r={30} fill={INK} />
      <Txt t={`${Math.round(v)}`} x={0} y={-95} size={96} color={v > 125 ? K.red : v > 90 ? K.gold : K.green} stroke={14} />
      <Txt t="BEATS / MIN" x={0} y={-30} size={34} color={INK} stroke={0} />
    </g>
  );
};

// ---------------------------------------------------------------- overlays
const Overlays: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotAt(f);
  const [st0, st1] = shotRange('stomach');
  const [mu0, mu1] = shotRange('muscles');
  const [ci0, ci1] = shotRange('cinema');
  const [co0, co1] = shotRange('counter');
  const [li0, li1] = shotRange('lights');
  const [cl0, cl1] = shotRange('close');
  const [fa0, fa1] = shotRange('fake');
  const [fb0, fb1] = shotRange('fake2');
  const [n0] = shotRange('nap');
  const [, n1] = shotRange('napside');
  const [ni0] = shotRange('night');
  const [nc0] = shotRange('nightclose');
  const [, fr1] = shotRange('frantic');
  const [k0] = shotRange('king');
  const lastBeat = [...BEATS].reverse().find((b) => b <= f) ?? 0;
  const thump = Math.max(0, 1 - (f - lastBeat) / 6);
  // counter: 0 -> 100,000 over the line
  const meA = word('me', 'hundred', 0.3);
  const cnt = 100000 * interpolate(f, [meA - 4, F1('me') - 20], [0, 1], {...clamp, easing: (t) => 1 - (1 - t) ** 3});
  // 4:00 timer runs out at "lights"
  const tA = word('stop', 'four', 0.4);
  const secs = interpolate(f, [tA, B.lightsout], [240, 0], clamp);
  const bil = word('billion', 'three', 0.05);
  const zero = word('billion', 'zero', 0.6);
  return (
    <svg width={WIDTH} height={HEIGHT} viewBox={`0 0 ${WIDTH} ${HEIGHT}`} style={{position: 'absolute', inset: 0}}>
      {/* the question, in the first second */}
      {f < st0 && (
        <Card x={540} y={240} w={900} h={210} s={inOut(f, 0, st0)} rot={-2}>
          <Txt t="WHY IS YOUR HEART" x={0} y={-38} size={70} color={INK} stroke={0} />
          <Txt t="NEVER TIRED?" x={0} y={44} size={92} color={K.red} stroke={12} />
        </Card>
      )}
      {shot === 'stomach' && <OffTag f={f} who="STOMACH" color="#FF8A3D" a={st0 + 4} b={st1} />}
      {shot === 'muscles' && <OffTag f={f} who="MUSCLES" color={K.red} a={mu0 + 4} b={mu1} />}
      {shot === 'cinema' && <OffTag f={f} who="BRAIN" color={K.purple} a={ci0 + 4} b={ci1} />}
      {shot === 'counter' && (
        <Card x={540} y={270} w={820} h={240} s={inOut(f, co0 + 2, co1) * (1 + 0.05 * thump)} rot={-2}>
          <Txt t={fmt(cnt)} x={0} y={-22} size={140} color={K.red} />
          <Txt t="BEATS EVERY DAY" x={0} y={78} size={48} color={INK} stroke={0} />
        </Card>
      )}
      {shot === 'lights' && f >= tA - 4 && (
        <Card x={540} y={260} w={520} h={200} s={inOut(f, tA - 4, li1)} fill={INK}>
          <Txt t={`${Math.floor(secs / 60)}:${String(Math.floor(secs % 60)).padStart(2, '0')}`} x={0} y={8} size={150} color={secs < 1 ? K.red : K.gold} stroke={0} />
        </Card>
      )}
      {shot === 'close' && f >= bil - 4 && (
        <Card x={540} y={270} w={900} h={270} s={inOut(f, bil - 4, cl1)} fill={INK} rot={-2}>
          <Txt t="3,000,000,000" x={0} y={-50} size={108} color={K.gold} stroke={0} />
          <Txt t="BEATS IN A LIFETIME" x={0} y={28} size={42} color={K.white} stroke={0} />
          {f >= zero && <Txt t="DAYS OFF: 0" x={0} y={92} size={60} color={K.red} stroke={0} s={pop(f, zero)} />}
        </Card>
      )}
      {shot === 'fake' && <Nope f={f} t="COFFEE?" a={fa0 + 2} x={B.cupout} b={fa1} />}
      {shot === 'fake2' && <Nope f={f} t="BATTERY?" a={fb0 + 2} x={B.batout} b={fb1} />}
      {f >= word('nap', 'between', 0.3) - 4 && f < n1 && <NapBar f={f} a={word('nap', 'between', 0.3) - 4} b={n1} />}
      {f >= ni0 + 8 && f < fr1 && (nc0 <= f ? <g transform="translate(820 560) scale(0.55) translate(-540 -330)"><Gauge f={f} a={ni0 + 8} b={fr1} /></g> : <Gauge f={f} a={ni0 + 8} b={fr1} />)}
      {f >= nc0 && f < fr1 && <NapBar f={f} a={nc0} b={fr1} y={250} />}
      {shot === 'king' && f >= k0 && f < B.grow + 6 && <Txt t="SLEEP" x={540} y={300} size={150} color={K.blue} s={pop(f, k0 + 4)} rot={-4} />}
      {f >= endCard && (
        <g>
          <rect x={-60} y={-60} width={1200} height={2100} fill={INK} opacity={0.5 * Math.min(1, (f - endCard) / 6)} />
          <Txt t="YOUR HEART RESTS" x={540} y={640} size={92} color={K.white} s={pop(f, endCard)} />
          <Txt t="BETWEEN EVERY BEAT" x={540} y={760} size={92} color={K.gold} s={pop(f, endCard + 8)} />
          <Txt t="SLEEP = LONGER NAPS" x={540} y={920} size={84} color={K.blue} s={pop(f, endCard + 18)} />
          <Txt t="Which organ next? Comment!" x={540} y={1100} size={56} color={K.white} s={Math.min(1, pop(f, endCard + 30))} stroke={10} />
        </g>
      )}
    </svg>
  );
};

// ---------------------------------------------------------------- captions (one or two words, mid-lower)
const WEAK = new Set(['A', 'AN', 'OR', 'IT', 'OF', 'TO', 'ON', 'IN', 'MY', 'THE', 'AND', 'FOR', 'IS', 'I', "I'VE", 'YOUR', 'HE', 'AM', 'ME', 'SO', 'BUT', 'THEN', 'ONE', 'NOW', 'GO', 'AT', 'ALL', 'THIS', 'EVERY']);
const STRESS = new Set(['EXCEPT', 'NAPS', 'NAP', 'LIMP', 'MOVIES', 'THOUSAND', 'LIGHTS', 'BILLION', 'ZERO', 'TIRED', 'NOPE', 'BEAT', 'BEAT.', 'NAPPED', 'SHRINKING', 'FASTER', 'FIFTY', 'SLEEP', 'AWAKE', 'OFF']);
type W = {text: string; start: number; end: number; stress: boolean};
const bare = (s: string) => s.replace(/[^A-Z']/g, '');
const WORDS: W[] = dialogue.flatMap((l) => {
  const t = T[l.id];
  if (!t) return [];
  const base = l.fromFrame + (l.delay ?? 0);
  const lineEnd = Math.max(base + t.voicedTo, Math.min(l.toFrame, base + t.voicedTo + 10));
  const raw = t.words.map((w, i) => ({text: w.text.replace(/^\.+/, '').toUpperCase(), start: base + w.frame, end: i < t.words.length - 1 ? base + t.words[i + 1].frame : lineEnd}));
  const out: W[] = [];
  let carry: {text: string; start: number} | null = null;
  for (let i = 0; i < raw.length; i++) {
    const r = raw[i];
    const text: string = carry ? `${carry.text} ${r.text}` : r.text;
    const start: number = carry ? carry.start : r.start;
    carry = null;
    if (WEAK.has(bare(r.text)) && !/[.!?,]$/.test(r.text) && i < raw.length - 1) {
      carry = {text, start};
      continue;
    }
    out.push({text, start, end: r.end, stress: text.split(" ").some((x: string) => STRESS.has(bare(x)))});
  }
  if (carry) out.push({...carry, end: raw[raw.length - 1].end, stress: false});
  return out;
});

const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const w = WORDS.find((x) => f >= x.start && f < x.end);
  if (!w || f >= endCard) return null;
  const t = f - w.start;
  const s = w.stress ? interpolate(t, [0, 3, 6], [1.3, 1.06, 1], clamp) : interpolate(t, [0, 2, 4], [0.85, 1.05, 1], clamp);
  const base = w.stress ? 128 : 108;
  const size = w.text.length > 9 ? Math.max(76, base - (w.text.length - 9) * 7) : base;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 40, right: 40, top: 1560, transform: `translateY(-50%) scale(${s}) rotate(-2deg)`, textAlign: 'center', fontFamily: CAPTION_FONT, fontSize: size, lineHeight: 1.05, letterSpacing: 2, color: w.stress ? K.gold : K.white, WebkitTextStroke: `16px ${INK}`, paintOrder: 'stroke fill', textShadow: '0 8px 0 rgba(0,0,0,0.35)'}}>
        {w.text}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- sound
const a = (n: string) => `assets/audio/lib/${n}.mp3`;
const voicedEnd = (id: string) => F0(id) + delayOf(id) + (T[id]?.voicedTo ?? 0);
const beatVol = (f: number) => {
  const s = shotAt(f);
  if (s === 'lights' && f >= B.lightsout && f < B.lightsout + 26) return 0;
  if (['counter', 'close', 'night', 'nightclose', 'frantic', 'heroclose'].includes(s)) return 0.75;
  if (['stomach', 'muscles', 'cinema', 'sky'].includes(s)) return 0.18;
  if (['king', 'party', 'end'].includes(s)) return 0.3;
  return 0.45;
};
const CUES: {file: string; at: number; vol: number}[] = [
  {file: a('button'), at: B.lightsout, vol: 0.9}, // lights out
  {file: a('scratch'), at: B.lightsout, vol: 0.5},
  {file: a('button'), at: B.lightsout + 16, vol: 0.6}, // ...flicker back
  {file: a('swish'), at: B.cupin, vol: 0.5}, // coffee slides in
  {file: a('shove'), at: B.cupout, vol: 0.9}, // shoved off the table
  {file: a('boing'), at: B.cupout + 3, vol: 0.35},
  {file: a('swish'), at: B.batin, vol: 0.5},
  {file: a('shove'), at: B.batout, vol: 0.9},
  {file: a('squeak'), at: B.wink, vol: 0.4}, // the wink
  {file: a('boing'), at: B.jaw, vol: 0.5}, // jaw drop
  ...[B.can0, B.can1, B.can2].map((c) => ({file: a('metal_slam'), at: c + 19, vol: 0.45})), // energy cans land
  ...Array.from({length: 6}, (_, i) => ({file: a('tick'), at: Math.round(B.offs[0] + ((B.offs[1] - B.offs[0]) * i) / 6), vol: 0.5})), // windows go dark
  {file: a('boing'), at: B.grow, vol: 0.6}, // the bed springs to king size
  {file: a('success'), at: B.grow + 4, vol: 0.5},
  {file: a('alert'), at: F0('awake') - 10, vol: 0.5}, // party
  {file: a('boing'), at: endCard, vol: 0.4},
  // the "huss huss" signature (as in the In-this-town refs): after the hook, back to work, the night climax, the outro
  {file: 'assets/audio/heart/huss_hook.mp3', at: voicedEnd('except') + 2, vol: 0.9},
  {file: 'assets/audio/heart/huss_short.mp3', at: voicedEnd('stop') + 2, vol: 0.9},
  {file: 'assets/audio/heart/huss_night.mp3', at: voicedEnd('night') + 1, vol: 0.9},
  {file: 'assets/audio/heart/huss_outro.mp3', at: voicedEnd('exceptme') + 4, vol: 0.9},
];
const musicVol = (fr: number) => {
  if (fr >= B.lightsout && fr < B.lightsout + 20) return 0;
  const s = shotAt(fr);
  if (s === 'sky') return 0.05;
  if (s === 'party') return 0.2;
  return 0.12;
};

const HeartSound: React.FC = () => (
  <>
    <Html5Audio src={staticFile(a('music_lemon'))} loop volume={musicVol} />
    {dialogue.map((l) => (
      <Sequence key={l.id} name={`VO ${l.id}`} from={l.fromFrame + (l.delay ?? 0)} durationInFrames={Math.max(1, (T[l.id]?.durationFrames ?? 1) + 2)} layout="none">
        <Html5Audio src={staticFile(l.voiceFile)} />
      </Sequence>
    ))}
    {BEATS.filter((b) => beatVol(b) > 0).map((b) => (
      <React.Fragment key={b}>
        <Sequence name="lub" from={b} durationInFrames={12} layout="none">
          <Html5Audio src={staticFile(a('heart_lub'))} volume={beatVol(b)} />
        </Sequence>
        <Sequence name="dub" from={b + 5} durationInFrames={9} layout="none">
          <Html5Audio src={staticFile(a('heart_dub'))} volume={beatVol(b) * 0.8} />
        </Sequence>
      </React.Fragment>
    ))}
    {CUES.map((c, i) => (
      <Sequence key={i} name={`SFX ${c.file.split('/').pop()}`} from={Math.max(0, c.at)} layout="none">
        <Html5Audio src={staticFile(c.file)} volume={(fr) => c.vol * Math.min(1, (B.total - 1 - (c.at + fr)) / 8)} />
      </Sequence>
    ))}
    {CUTS.map((c, i) => (
      <Sequence key={`w${i}`} name="whip" from={c} durationInFrames={20} layout="none">
        <Html5Audio src={staticFile(a('swish'))} volume={0.28} />
      </Sequence>
    ))}
  </>
);

/** "In this body, every organ takes a day off. Except me." — why your heart never gets tired (3D). */
export const HeartShort: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: '#3FA0FF'}}>
    <Picture />
    <Overlays />
    <HeartSound />
    <Captions />
  </AbsoluteFill>
);

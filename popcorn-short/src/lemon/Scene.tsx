import React from 'react';
import {Easing, interpolate, random, spring, useCurrentFrame} from 'remotion';
import {FPS, SPRING, clamp, fontFamily} from '../theme';
import {Cavity} from '../enamelv3/Backdrop';
import {ShadeDefs, XTooth} from '../enamelv3/XTooth';
import type {XEyes} from '../enamelv3/XTooth';
import {CAPTION_FONT, X} from '../enamelv3/style';
import {Brain, Googly, PointDown, SoftShadeDefs} from '../gap/Props';
import type {Face} from '../gap/Props';
import {PhDial, Saliva, Twinkle} from '../soda/Props';
import {L, TOTAL_FRAMES, dialogue} from '../audio/lemonDialogue';
import timings from '../audio/lemonTimings.json';

const sp = (f: number, at: number, cfg = SPRING) => spring({frame: f - at, fps: FPS, config: cfg});
const T = timings as unknown as Record<string, {mouth: number[]; words: {text: string; frame: number}[]}>;
export const talkOf = (f: number, who: string) => {
  for (const l of dialogue) {
    if (l.character !== who) continue;
    const m = T[l.id]?.mouth;
    if (m && f >= l.fromFrame && f < l.fromFrame + m.length) return ((m[f - l.fromFrame] ?? 0) * 2 + (m[f - l.fromFrame - 1] ?? 0)) / 3;
  }
  return 0;
};
/** frame where a given word of a line is spoken (falls back to a fraction of the line) */
const wordAt = (id: string, word: string, frac: number) => {
  const l = L(id);
  const w = T[id]?.words?.find((x) => x.text.toLowerCase().replace(/[^a-z]/g, '') === word);
  return w ? l.from + w.frame : Math.round(l.from + (l.to - l.from) * frac);
};

// ======================================================================= beats (from the voice timeline)
export const B = (() => {
  const tongue = L('sour').from - 8;
  const squeeze = L('alert').from - 34;
  const stopHQ = L('stop').from - 6;
  const freeze = L('stop').to + 2;
  const scrub = L('scrub').from - 6;
  const saliva = L('saliva').from - 18;
  const rule = L('rule').from - 6;
  const again = L('again').from - 34;
  return {
    drip: 18,
    tongue,
    lick: L('sour').from - 2,
    backOut: L('sour').to + 6,
    shoves: [L('first').from + 6, L('first').from + 22, L('notyou').from + 2, L('notyou').from + 16] as const,
    squeeze,
    wave: [squeeze + 6, squeeze + 40] as const,
    dial: L('alert').from + 8,
    needle: [L('alert').from + 14, L('alert').from + 34] as const,
    dialOut: Math.min(L('alert').to + 12, L('minerals').from - 8),
    minerals: [L('minerals').from - 8, L('quiz').from - 6] as const,
    quiz: [L('quiz').from - 6, L('brush').from - 26] as const,
    countdown: [L('quiz').to, L('quiz').to + 12, L('quiz').to + 24] as const,
    ow: L('ow').from - 2,
    stronger: [L('stronger').from - 4, L('stronger').to + 6] as const,
    draw: L('brush').from - 26,
    glint: L('brush').from - 6,
    stopHQ,
    slam: L('stop').from + 2,
    freeze,
    scrub,
    strokes: [scrub + 14, scrub + 30, scrub + 46, scrub + 62] as const,
    saliva,
    rule,
    rinse: wordAt('rule', 'rinse', 0.02),
    wait: wordAt('rule', 'wait', 0.36),
    brushStep: wordAt('rule', 'then', 0.7),
    again,
    end: L('again').to + 10,
    total: TOTAL_FRAMES,
  };
})();
const HOLDS: [number, number][] = [...B.shoves.map((s): [number, number] => [s, 2]), [B.slam, 3]];
const held = (f: number) => {
  for (const [at, n] of HOLDS) if (f >= at && f < at + n) return at;
  return f;
};

// ======================================================================= mouth world (screen = world in the wide shot)
const LG = 1300;
const S = 1.15;
const LEFT_X = 175;
const MO_X = 540;
const RIGHT_X = 905;
const lower = (cx: number, s = S) => ({left: cx - 200 * s, top: LG - 320 * s, scale: s});
const UG = 330;
const upper = (cx: number) => ({left: cx - 200 * 1.0, top: UG - 320 * 1.0, scale: 1.0});
const blinkSeed = (seed: string) => ({every: 80 + Math.floor(random(`${seed}b`) * 80), off: Math.floor(random(`${seed}o`) * 80)});
const blink = (f: number, seed: string, e: XEyes): XEyes => {
  const j = blinkSeed(seed);
  return e === 'open' && (f + j.off) % j.every < 4 ? 'closed' : e;
};

// ======================================================================= props
export const Lemon: React.FC<{x: number; y: number; s: number; f: number; squeeze?: number; face?: Face}> = ({x, y, s, f, squeeze = 0, face}) => {
  const sx = 1 + squeeze * 0.35;
  const sy = 1 - squeeze * 0.3;
  return (
    <g transform={`translate(${x} ${y}) scale(${s * sx} ${s * sy}) rotate(${Math.sin(f * 0.08) * 4})`}>
      <circle r={240} fill="#FFD23A" stroke={X.line} strokeWidth={10} />
      <circle r={205} fill="#FFF6C8" />
      <circle r={190} fill="#FFE780" stroke="#F2C230" strokeWidth={4} />
      {Array.from({length: 8}).map((_, i) => {
        const a = (i / 8) * Math.PI * 2;
        return <line key={i} x1={Math.cos(a) * 30} y1={Math.sin(a) * 30} x2={Math.cos(a) * 186} y2={Math.sin(a) * 186} stroke="#FFF6C8" strokeWidth={12} strokeLinecap="round" />;
      })}
      <circle r={30} fill="#FFF6C8" />
      <ellipse cx={-90} cy={-120} rx={50} ry={20} fill="#FFFFFF" opacity={0.6} transform="rotate(-35 -90 -120)" />
      <Googly x={0} y={10} s={1.6} eyes="open" brows="angry" mouth="grin" look={[0, 16]} {...face} />
    </g>
  );
};

export const Toothbrush: React.FC<{x: number; y: number; rot: number; s?: number; glint?: number}> = ({x, y, rot, s = 1, glint = 0}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <rect x={-22} y={-40} width={44} height={420} rx={22} fill="#3FA2F7" stroke={X.ink} strokeWidth={8} />
    <rect x={-10} y={40} width={20} height={250} rx={10} fill="#8FD0FF" opacity={0.8} />
    <rect x={-34} y={-150} width={68} height={120} rx={14} fill="#3FA2F7" stroke={X.ink} strokeWidth={8} />
    {Array.from({length: 5}).map((_, i) => (
      <rect key={i} x={-34} y={-140 + i * 22} width={-60} height={14} rx={6} fill="#FFFFFF" stroke={X.ink} strokeWidth={4} transform="scale(-1 1)" />
    ))}
    {glint > 0 && (
      <g transform={`translate(30 -190) scale(${glint}) rotate(${glint * 90})`}>
        <path d="M 0 -60 L 12 -12 L 60 0 L 12 12 L 0 60 L -12 12 L -60 0 L -12 -12 Z" fill="#FFFFFF" stroke={X.ink} strokeWidth={4} />
      </g>
    )}
  </g>
);

const Glass: React.FC<{x: number; y: number; tip: number; f: number}> = ({x, y, tip, f}) => (
  <g transform={`translate(${x} ${y}) rotate(${-tip * 60})`}>
    <path d="M -60 -90 L 60 -90 L 46 90 L -46 90 Z" fill="#DFF4FF" stroke={X.ink} strokeWidth={8} strokeLinejoin="round" />
    <path d={`M -54 ${-30 + tip * 30} L 54 ${-30 + tip * 30} L 46 90 L -46 90 Z`} fill="#6CC4FF" opacity={0.85} />
    {tip > 0.5 && <path d={`M 60 -90 Q 110 -40 ${100 + Math.sin(f) * 4} 40`} stroke="#6CC4FF" strokeWidth={16} fill="none" strokeLinecap="round" transform="rotate(60 60 -90)" />}
  </g>
);
const Clock: React.FC<{x: number; y: number; t: number}> = ({x, y, t}) => (
  <g transform={`translate(${x} ${y})`}>
    <circle r={100} fill="#FFFFFF" stroke={X.ink} strokeWidth={9} />
    {Array.from({length: 12}).map((_, i) => {
      const a = (i / 12) * Math.PI * 2;
      return <line key={i} x1={Math.cos(a) * 78} y1={Math.sin(a) * 78} x2={Math.cos(a) * 90} y2={Math.sin(a) * 90} stroke={X.ink} strokeWidth={6} />;
    })}
    <path d={`M 0 0 L 0 -82 A 82 82 0 ${t > 0.5 ? 1 : 0} 1 ${Math.sin(t * Math.PI) * 82} ${-Math.cos(t * Math.PI) * 82} Z`} fill="#7BE08F" opacity={0.6} />
    <line x1={0} y1={0} x2={Math.sin(t * Math.PI) * 74} y2={-Math.cos(t * Math.PI) * 74} stroke={X.red} strokeWidth={10} strokeLinecap="round" />
    <circle r={12} fill={X.ink} />
  </g>
);

/** Close-up tongue with a face. */
const TongueFace: React.FC<{f: number; face: Face; sweat?: boolean; squish?: number}> = ({f, face, sweat, squish = 0}) => (
  <g>
    <path d={`M -160 1920 L -160 ${1250 + squish} C -120 ${640 + squish}, 1200 ${640 + squish}, 1240 ${1250 + squish} L 1240 1920 Z`} fill="#F07A92" stroke={X.line} strokeWidth={12} />
    <path d={`M -160 1920 L -160 ${1250 + squish} C -120 ${640 + squish}, 1200 ${640 + squish}, 1240 ${1250 + squish} L 1240 1920 Z`} fill="url(#tongueShade)" />
    <path d={`M 540 ${830 + squish} C 530 1100, 550 1400, 540 1920`} stroke="#D35A75" strokeWidth={14} fill="none" strokeLinecap="round" />
    {Array.from({length: 40}).map((_, i) => (
      <circle key={i} cx={120 + random(`tb${i}`) * 840} cy={820 + squish + random(`tc${i}`) * 1000} r={6 + random(`td${i}`) * 6} fill="#F9A3B4" />
    ))}
    <path d={`M 160 ${900 + squish} C 280 ${800 + squish}, 480 ${780 + squish}, 640 ${790 + squish}`} stroke="#FFC2CF" strokeWidth={22} fill="none" strokeLinecap="round" opacity={0.8} />
    <Googly x={540} y={1130 + squish * 0.6} s={2.8} {...face} />
    {sweat &&
      [0, 1].map((i) => {
        const t = ((f + i * 14) % 28) / 28;
        return <path key={i} transform={`translate(${200 + i * 680} ${980 + t * 80})`} d="M 0 -30 C 12 -12, 20 0, 20 9 A 20 20 0 0 1 -20 9 C -20 0, -12 -12, 0 -30 Z" fill="#9ED8FF" stroke={X.ink} strokeWidth={4} opacity={1 - t * 0.6} />;
      })}
  </g>
);

/** A liquid wave: the crest sweeps right→left over the crowns, the sheet behind it drains away. */
const Wave: React.FC<{t: number; color: string}> = ({t, color}) => {
  const fx = 1150 - Math.min(1, t / 0.7) * 1500;
  const level = t < 0.7 ? 0 : (t - 0.7) / 0.3;
  const top = LG - 470 + level * 470;
  return (
    <g opacity={0.62 * (1 - level * 0.6)}>
      <path d={`M ${fx} ${LG} L ${fx} ${top + 40} C ${fx + 40} ${top - 70}, ${fx + 170} ${top - 80}, ${fx + 230} ${top} L 1300 ${top} L 1300 ${LG} Z`} fill={color} stroke={X.line} strokeWidth={6} />
      <path d={`M ${fx + 30} ${top - 10} C ${fx + 70} ${top - 60}, ${fx + 150} ${top - 60}, ${fx + 200} ${top}`} stroke="#FFFFFF" strokeWidth={12} fill="none" strokeLinecap="round" opacity={0.8} />
      {t < 0.7 && [0, 1, 2, 3].map((i) => <circle key={i} cx={fx + 20 + i * 50} cy={top - 90 - (i % 2) * 40} r={14 - i * 2} fill={color} stroke={X.line} strokeWidth={4} />)}
    </g>
  );
};

// ======================================================================= the mouth (wide)
const Mouth: React.FC<{f: number; gray?: boolean}> = ({f}) => {
  // lemon: lowers on a spotlight, later squeezed, then leaves
  const lemonY = f < B.squeeze ? interpolate(f, [0, 34], [-420, 380], {...clamp, easing: Easing.out(Easing.back(1.2))}) : interpolate(f, [B.squeeze + 30, B.squeeze + 54], [380, -500], {...clamp, easing: Easing.in(Easing.quad)});
  const squeeze = f >= B.squeeze && f < B.squeeze + 30 ? Math.sin(((f - B.squeeze) / 30) * Math.PI) : 0;
  const lemonOn = f < B.squeeze + 54;
  // shoves: the two molars bump toward each other
  const bump = B.shoves.reduce((acc, s, i) => acc + (f >= s - 4 && f < s + 10 ? Math.sin(((f - s + 4) / 14) * Math.PI) * (i % 2 === 0 ? 1 : -1) : 0), 0);
  // acid: chalky enamel, then saliva repairs
  const ero = f < B.saliva + 10 ? interpolate(f, [B.wave[0] + 10, B.dial + 10], [0, 0.45], clamp) : interpolate(f, [B.saliva + 10, B.saliva + 50], [0.45, 0.05], clamp);
  // brush draw: the hero pose
  const draw = sp(f, B.draw, {mass: 1, damping: 10});
  const brushOn = f >= B.draw && f < B.saliva;
  const fight = f >= B.shoves[0] - 6 && f < B.squeeze;
  const scared = f < B.shoves[0] - 6;
  const acid = f >= B.squeeze && f < B.draw;
  const happy = f >= B.saliva + 30;
  const moFace: {eyes: XEyes; brows: any; mouth: any; arms: any; look: [number, number]} = scared
    ? {eyes: 'wide', brows: 'worried', mouth: 'o', arms: 'panic', look: [0, -24]}
    : fight
      ? {eyes: 'squeeze', brows: 'angry', mouth: 'yell', arms: 'panic', look: [-10, 0]}
      : acid
        ? {eyes: 'wide', brows: 'worried', mouth: 'yell', arms: 'panic', look: [0, -10]}
        : brushOn
          ? {eyes: 'half', brows: 'proud', mouth: 'grin', arms: 'flex', look: [12, -10]}
          : happy
            ? {eyes: blink(f, 'mo', 'open'), brows: 'none', mouth: 'grin', arms: 'rest', look: [0, 0]}
            : {eyes: 'open', brows: 'none', mouth: 'smile', arms: 'rest', look: [0, 0]};
  const leftyFace: {eyes: XEyes; brows: any; mouth: any; arms: any} = scared
    ? {eyes: 'wide', brows: 'worried', mouth: 'o', arms: 'panic'}
    : fight
      ? {eyes: 'squeeze', brows: 'angry', mouth: 'yell', arms: 'panic'}
      : acid
        ? {eyes: 'wide', brows: 'worried', mouth: 'o', arms: 'panic'}
        : f >= B.stronger[0] && f < B.stronger[1]
          ? {eyes: 'open', brows: 'proud', mouth: 'grin', arms: 'flex'}
          : happy
          ? {eyes: blink(f, 'lefty', 'open'), brows: 'none', mouth: 'grin', arms: 'rest'}
          : {eyes: blink(f, 'lefty', 'half'), brows: 'none', mouth: 'smile', arms: 'rest'};
  const wave = interpolate(f, B.wave, [0, 1], clamp);
  const salivaIn = sp(f, B.saliva, {mass: 1, damping: 13});
  const salivaOn = f >= B.saliva && f < B.rule + 20;
  return (
    <g>
      {/* spotlight on the threat */}
      {lemonOn && <path d={`M 400 -100 L 680 -100 L 900 ${LG} L 180 ${LG} Z`} fill="#FFF3B0" opacity={0.14} />}
      {/* upper jaw: faded row + gum */}
      <g opacity={0.55}>
        {[LEFT_X, MO_X, RIGHT_X].map((x, i) => (
          <XTooth key={i} {...upper(x)} flip faceless pulp={false} frame={f} tilt={(random(`u${i}`) - 0.5) * 4} />
        ))}
      </g>
      <rect x={-60} y={-200} width={1200} height={UG - 70 + 200} fill={X.gum} stroke={X.line} strokeWidth={6} />
      <rect x={-60} y={LG + 70} width={1200} height={700} fill={X.bone} stroke={X.line} strokeWidth={6} />
      {Array.from({length: 30}).map((_, i) => (
        <ellipse key={i} cx={random(`lb${i}`) * 1080} cy={LG + 150 + random(`ly${i}`) * 450} rx={9 + random(`lr${i}`) * 12} ry={6 + random(`lq${i}`) * 8} fill={X.boneDot} opacity={0.7} />
      ))}
      <XTooth {...lower(RIGHT_X)} faceless shade pulp={false} frame={f} tilt={2} erosion={ero * 0.6} />
      <XTooth {...lower(LEFT_X)} left={LEFT_X - 200 * S + bump * 26} tilt={-2 + bump * 8} shade pulp={false} frame={f} erosion={ero} look={[18, -8]} talk={talkOf(f, 'lefty')} {...leftyFace} />
      <XTooth {...lower(MO_X)} left={MO_X - 200 * S - bump * 26} tilt={1 - bump * 8} shade pulp={false} frame={f} erosion={ero} sweat={acid ? 3 : 0} talk={talkOf(f, 'mo')} {...moFace} />
      <rect x={-60} y={LG} width={1200} height={110} fill={X.gum} stroke={X.line} strokeWidth={6} />
      <path d={`M -20 ${LG + 52} Q 540 ${LG + 70} 1100 ${LG + 52}`} stroke={X.gumLight} strokeWidth={16} fill="none" strokeLinecap="round" opacity={0.85} />
      {/* shove impact stars */}
      {B.shoves.map((s, i) =>
        f >= s && f < s + 10 ? (
          <g key={i} transform={`translate(${360} ${LG - 300}) scale(${1 - (f - s) / 12})`}>
            <path d="M 0 -50 L 14 -14 L 50 0 L 14 14 L 0 50 L -14 14 L -50 0 L -14 -14 Z" fill={X.gold} stroke={X.ink} strokeWidth={5} />
          </g>
        ) : null,
      )}
      {/* juice wave rolls over the crowns, then drains, leaving fizz */}
      {wave > 0 && wave < 1 && <Wave t={wave} color="#FFE34D" />}
      {f >= B.wave[0] + 10 && f < B.draw &&
        Array.from({length: 14}).map((_, i) => {
          const t = ((f * 1.3 + i * 17) % 40) / 40;
          return <circle key={i} cx={60 + random(`fz${i}`) * 960} cy={LG - 380 + random(`fy${i}`) * 300 - t * 80} r={6 + (i % 3) * 4} fill="none" stroke="#FFFFFF" strokeWidth={4} opacity={(1 - t) * 0.9} />;
        })}
      {lemonOn && (
        <g>
          <Lemon x={MO_X} y={lemonY} s={0.95} f={f} squeeze={squeeze} face={squeeze > 0.2 ? {mouth: 'yell', eyes: 'squeeze'} : undefined} />
          {f >= B.drip && f < B.drip + 30 && <path transform={`translate(${MO_X + 40} ${lemonY + 180 + (f - B.drip) * 14})`} d="M 0 -26 C 10 -10, 18 0, 18 8 A 18 18 0 0 1 -18 8 C -18 0, -10 -10, 0 -26 Z" fill="#FFE34D" stroke={X.ink} strokeWidth={4} />}
        </g>
      )}
      {brushOn && <Toothbrush x={MO_X + 200} y={LG - 420 + (1 - draw) * 600} rot={interpolate(draw, [0, 1], [40, -18])} s={0.9} glint={f >= B.glint ? Math.max(0, 1 - Math.abs(f - B.glint - 6) / 8) : 0} />}
      {salivaOn && (
        <g>
          {f < B.saliva + 34 && <Wave t={interpolate(f, [B.saliva, B.saliva + 34], [0, 1], clamp)} color="#8FD8FF" />}
          <Saliva x={1340 - salivaIn * 540 - interpolate(f, [B.saliva + 34, B.rule - 6], [0, 560], {...clamp, easing: Easing.inOut(Easing.quad)})} y={720 + Math.sin(f * 0.25) * 14} s={1.3} rot={-8} f={f} wipe eyes="open" mouth="grin" brows="proud" look={[-12, 6]} talk={talkOf(f, 'saliva')} />
        </g>
      )}
      {happy && [0, 1, 2].map((i) => {
        // each tooth sparkles as Saliva passes over it (right to left)
        const passAt = interpolate(i, [0, 2], [B.rule - 20, B.saliva + 40]);
        return f >= passAt ? <Twinkle key={i} x={[LEFT_X + 60, MO_X - 90, RIGHT_X - 40][i]} y={LG - 330} s={Math.max(0.4, Math.sin((f - passAt) * 0.2)) * 1.1} /> : null;
      })}
    </g>
  );
};

// ======================================================================= the Brain room + STOP button
const BrainRoom: React.FC<{f: number}> = ({f}) => {
  const slammed = f >= B.slam;
  const press = slammed ? Math.min(1, (f - B.slam + 1) / 2) : 0;
  const blink = Math.floor(f / 6) % 2 === 0;
  return (
    <g>
      <Cavity />
      <path d={`M 540 110 L ${blink ? 120 : 960} -40 L ${blink ? 300 : 780} -40 Z`} fill="#FF4040" opacity={0.25} />
      <rect x={200} y={170} width={680} height={330} rx={34} fill="#3A1A1E" stroke={X.ink} strokeWidth={9} />
      <rect x={226} y={196} width={628} height={278} rx={20} fill="#24110F" />
      <text x={540} y={300} textAnchor="middle" fontFamily={CAPTION_FONT} fontSize={64} fill={blink ? '#FF5050' : '#FF9A9A'}>
        ENAMEL: SOFT
      </text>
      <text x={540} y={400} textAnchor="middle" fontFamily={CAPTION_FONT} fontSize={46} fill="#FFFFFF">
        BRUSHING = DANGER
      </text>
      <path d="M -60 1460 L 1140 1460 L 1140 1990 L -60 1990 Z" fill="#E9CFA9" stroke={X.ink} strokeWidth={8} />
      <rect x={-60} y={1460} width={1200} height={34} fill="#D7B88C" stroke={X.ink} strokeWidth={6} />
      {/* the giant STOP button */}
      <g transform="translate(690 1450)">
        <rect x={-150} y={-40} width={300} height={56} rx={16} fill="#555B66" stroke={X.ink} strokeWidth={8} />
        <ellipse cx={0} cy={-44 + press * 22} rx={120} ry={46} fill={X.red} stroke={X.ink} strokeWidth={8} />
        <text x={0} y={-36 + press * 22} textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={50} fill="#FFFFFF">
          STOP
        </text>
      </g>
      <Brain x={430} y={1170} s={1.1} frame={f} armsUp={!slammed} eyes="wide" brows="angry" mouth="yell" look={[30, 10]} talk={talkOf(f, 'brain')} />
      {slammed && f < B.slam + 24 && (
        <g stroke={X.gold} strokeWidth={12} strokeLinecap="round" opacity={1 - (f - B.slam) / 24}>
          {Array.from({length: 8}).map((_, i) => {
            const a = Math.PI + (i / 7) * Math.PI;
            const r = 150 + (f - B.slam) * 8;
            return <line key={i} x1={690 + Math.cos(a) * r} y1={1410 + Math.sin(a) * r * 0.6} x2={690 + Math.cos(a) * (r + 50)} y2={1410 + Math.sin(a) * (r + 50) * 0.6} />;
          })}
        </g>
      )}
    </g>
  );
};

// ======================================================================= scrub cutaway
const Scrub: React.FC<{f: number}> = ({f}) => {
  const k = 3.0;
  const left = 540 - 200 * k;
  const top = 380 - 20 * k;
  const stroke = Math.sin((f - B.scrub) * 0.38);
  const flakes = Array.from({length: 22}).map((_, i) => {
    const t = ((f - B.scrub) * 1.6 + i * 9) % 46;
    const x0 = 300 + random(`fl${i}`) * 480;
    return {x: x0 + (random(`fv${i}`) - 0.5) * 260 * (t / 46), y: 560 - t * 9 + (t * t) / 8, r: 6 + (i % 4) * 3, o: 1 - t / 46, rot: t * 12};
  });
  return (
    <g>
      <Cavity />
      <XTooth left={left} top={top} scale={k} shade pulp={false} frame={f} erosion={0.5} eyes="squeeze" brows="worried" mouth={f >= B.ow ? 'yell' : 'grit'} arms="none" talk={talkOf(f, 'mo')} />
      {f > B.scrub + 10 &&
        flakes.map((p, i) => <rect key={i} x={p.x} y={p.y} width={p.r * 2} height={p.r * 1.4} rx={3} fill="#F4F1E8" stroke="#C9BFAA" strokeWidth={2} opacity={p.o} transform={`rotate(${p.rot} ${p.x} ${p.y})`} />)}
      <Toothbrush x={540 + stroke * 170} y={330} rot={-90 + stroke * 6} s={1.15} />
      <text x={540} y={1180} textAnchor="middle" dominantBaseline="middle" fontFamily={fontFamily} fontWeight={700} fontSize={76} fill={X.white} stroke={X.ink} strokeWidth={14} paintOrder="stroke" strokeLinejoin="round" transform={`translate(540 1180) scale(${sp(f, B.scrub + 8)}) translate(-540 -1180)`}>
        Soft enamel
      </text>
      <path d="M 540 1120 Q 560 900 470 700" stroke="#FFFFFF" strokeWidth={10} fill="none" strokeLinecap="round" markerEnd="url(#lArrow)" opacity={sp(f, B.scrub + 12)} />
    </g>
  );
};

// ======================================================================= minerals cutaway: acid pulls crystals out of the enamel
const Minerals: React.FC<{f: number}> = ({f}) => {
  const t0 = B.minerals[0];
  const top = 980;
  const hex = (cx: number, cy: number, r: number) => `M ${cx + r} ${cy} L ${cx + r / 2} ${cy + r * 0.866} L ${cx - r / 2} ${cy + r * 0.866} L ${cx - r} ${cy} L ${cx - r / 2} ${cy - r * 0.866} L ${cx + r / 2} ${cy - r * 0.866} Z`;
  const cells: {x: number; y: number; row: number; i: number}[] = [];
  for (let row = 0; row < 7; row++) for (let i = 0; i < 12; i++) cells.push({x: 40 + i * 92 + (row % 2) * 46, y: top + 40 + row * 80, row, i});
  return (
    <g>
      <Cavity />
      {/* acid on top */}
      <rect x={-60} y={-60} width={1200} height={top + 60} fill="#F3D64B" />
      <rect x={-60} y={-60} width={1200} height={top + 60} fill="url(#lAcid)" />
      {Array.from({length: 18}).map((_, i) => {
        const t = ((f * 1.2 + i * 13) % 50) / 50;
        return <circle key={i} cx={40 + random(`mb${i}`) * 1000} cy={top - 20 - t * 700} r={6 + (i % 4) * 4} fill="none" stroke="#FFFFFF" strokeWidth={4} opacity={(1 - t) * 0.8} />;
      })}
      {/* enamel: a wall of mineral crystals */}
      <rect x={-60} y={top} width={1200} height={1000} fill="#E9E2CF" stroke={X.line} strokeWidth={8} />
      {cells.map((c) => {
        const loose = c.row === 0 && c.i % 2 === 0;
        const lift = loose ? Math.max(0, f - t0 - 16 - c.i * 3) : 0;
        if (lift > 70) return null;
        return <path key={`${c.row}-${c.i}`} d={hex(c.x + Math.sin(lift * 0.2 + c.i) * lift * 0.6, c.y - lift * 9, 40)} fill="#FFFFFF" stroke="#C9BFAA" strokeWidth={4} opacity={loose ? 1 - lift / 70 : 1} />;
      })}
      <Googly x={540} y={1230} s={1.6} eyes="wide" brows="worried" mouth="o" look={[0, -24]} />
      <text x={540} y={260} textAnchor="middle" dominantBaseline="middle" fontFamily={fontFamily} fontWeight={700} fontSize={76} fill={X.white} stroke={X.ink} strokeWidth={14} paintOrder="stroke" strokeLinejoin="round" transform={`translate(540 260) scale(${sp(f, t0 + 18)}) translate(-540 -260)`}>
        Minerals leaving!
      </text>
      <path d="M 540 320 Q 600 520 520 760" stroke="#FFFFFF" strokeWidth={10} fill="none" strokeLinecap="round" markerEnd="url(#lArrow)" opacity={sp(f, t0 + 22)} />
    </g>
  );
};

const Quiz: React.FC<{f: number}> = ({f}) => {
  if (f < B.quiz[0] || f >= B.quiz[1]) return null;
  const n = f >= B.countdown[2] ? 1 : f >= B.countdown[1] ? 2 : f >= B.countdown[0] ? 3 : null;
  const last = [...B.countdown].reverse().find((c) => f >= c) ?? B.quiz[0];
  const badge = (x: number, ch: string, label: string, d: number, icon: React.ReactNode) => (
    <g transform={`translate(${x} 640) scale(${sp(f, B.quiz[0] + d)})`}>
      <rect x={-200} y={-150} width={400} height={300} rx={34} fill="#FFFFFF" stroke={X.ink} strokeWidth={9} />
      <circle cx={-160} cy={-120} r={56} fill={X.gold} stroke={X.ink} strokeWidth={8} />
      <text x={-160} y={-114} textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={72} fill={X.ink}>
        {ch}
      </text>
      <g transform="translate(20 -10)">{icon}</g>
      <text x={0} y={110} textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={60} fill={X.ink}>
        {label}
      </text>
    </g>
  );
  return (
    <g>
      <Big text="BRUSH OR RINSE?" x={540} y={250} size={104} color="#FFFFFF" s={sp(f, B.quiz[0])} />
      {badge(275, 'A', 'BRUSH', 4, <g transform="scale(0.36)"><Toothbrush x={0} y={60} rot={-60} /></g>)}
      {badge(805, 'B', 'RINSE', 8, <g transform="scale(0.8)"><Glass x={0} y={0} tip={0} f={f} /></g>)}
      {n !== null && (
        <g transform={`translate(540 395) scale(${0.8 + 0.2 * sp(f, last)})`}>
          <circle r={70} fill="#FFFFFF" stroke={X.ink} strokeWidth={10} />
          <text y={8} textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={96} fill={X.red}>
            {n}
          </text>
        </g>
      )}
    </g>
  );
};

// ======================================================================= overlays
const Big: React.FC<{text: string; x: number; y: number; size: number; color: string; s: number; stroke?: number; rot?: number}> = ({text, x, y, size, color, s, stroke = 16, rot = 0}) =>
  s <= 0 ? null : (
    <text x={x} y={y} transform={`translate(${x} ${y}) scale(${s}) rotate(${rot}) skewX(-6) translate(${-x} ${-y})`} textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={size} fill={color} stroke={X.ink} strokeWidth={stroke} paintOrder="stroke">
      {text}
    </text>
  );

const RuleCards: React.FC<{f: number}> = ({f}) => {
  if (f < B.rinse - 4 || f >= B.again) return null;
  const card = (i: number, at: number, label: string, icon: React.ReactNode) => {
    const s = sp(f, at, {mass: 1, damping: 10});
    if (f < at) return null;
    const x = [190, 540, 890][i];
    return (
      <g transform={`translate(${x} 420) scale(${s})`}>
        <rect x={-155} y={-170} width={310} height={330} rx={30} fill="#FFFFFF" stroke={X.ink} strokeWidth={9} />
        <circle cx={-120} cy={-140} r={38} fill={X.gold} stroke={X.ink} strokeWidth={6} />
        <text x={-120} y={-136} textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={46} fill={X.ink}>
          {i + 1}
        </text>
        <g transform="translate(0 -20)">{icon}</g>
        <text x={0} y={128} textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={i === 1 ? 40 : 48} fill={X.ink}>
          {label}
        </text>
      </g>
    );
  };
  const tip = interpolate(f, [B.rinse + 4, B.rinse + 16], [0, 1], clamp);
  const clockT = interpolate(f, [B.wait + 4, B.wait + 30], [0, 1], {...clamp, easing: Easing.inOut(Easing.quad)});
  const scrubbing = Math.sin((f - B.brushStep) * 0.5) * 16;
  return (
    <g>
      {card(0, B.rinse, 'RINSE', <Glass x={0} y={0} tip={tip} f={f} />)}
      {card(1, B.wait, 'WAIT 30 MIN', <Clock x={0} y={0} t={clockT} />)}
      {card(
        2,
        B.brushStep,
        'BRUSH',
        <g>
          <g transform="scale(0.42)">
            <Toothbrush x={scrubbing * 2} y={40} rot={-60} />
          </g>
          {f >= B.brushStep + 12 && <path d="M 30 40 L 70 80 L 140 -10" stroke="#3FBF6A" strokeWidth={20} fill="none" strokeLinecap="round" strokeLinejoin="round" transform={`scale(${sp(f, B.brushStep + 12)})`} />}
        </g>,
      )}
    </g>
  );
};

const EndCard: React.FC<{f: number}> = ({f}) => {
  if (f < B.end) return null;
  const a = B.end;
  const words = ['SOUR?', 'RINSE.', 'WAIT.', 'THEN BRUSH.'];
  return (
    <g>
      <rect x={-60} y={-60} width={1200} height={2040} fill="#000" opacity={0.45 * Math.min(1, (f - a) / 6)} />
      <Big text={words[0]} x={540} y={470} size={150} color={X.gold} s={sp(f, a, {mass: 1, damping: 8})} stroke={20} rot={-4} />
      {words.slice(1).map((w, i) => (
        <Big key={w} text={w} x={540} y={680 + i * 150} size={i === 2 ? 130 : 120} color="#FFFFFF" s={sp(f, a + 10 + i * 7, {mass: 1, damping: 9})} />
      ))}
      <g opacity={Math.min(1, sp(f, a + 40))}>
        <Big text="DID YOU KNOW THIS? COMMENT" x={500} y={1260} size={56} color="#FFFFFF" s={1} stroke={12} />
        <PointDown x={1000} y={1250} s={0.75} bob={Math.sin(f * 0.35) * 10} />
      </g>
    </g>
  );
};

// ======================================================================= root
export const LemonScene: React.FC = () => {
  const f0 = useCurrentFrame();
  const f = held(f0);
  const inTongue = (f >= B.tongue && f < B.backOut) || f >= B.again;
  const inHQ = f >= B.stopHQ && f < B.freeze;
  const inFreeze = f >= B.freeze && f < B.scrub;
  const inScrub = f >= B.scrub && f < B.saliva;
  const inMinerals = f >= B.minerals[0] && f < B.minerals[1];
  // camera: punch in on the fight, the dial, the hero pose
  const punch = f >= B.shoves[0] - 6 && f < B.squeeze ? 1.12 : f >= B.draw && f < B.stopHQ ? 1.18 : 1;
  const cy = f >= B.draw && f < B.stopHQ ? 940 : 1000;
  const shakeAmp = f < 34 ? 0 : B.shoves.some((s) => f0 >= s && f0 < s + 6) ? 10 : f0 >= B.slam && f0 < B.slam + 8 ? 14 : inTongue && f < B.backOut && f >= B.lick ? 6 : 0;
  const sx = shakeAmp ? (random(`lsx${f0}`) - 0.5) * 2 * shakeAmp : 0;
  const sy = shakeAmp ? (random(`lsy${f0}`) - 0.5) * 2 * shakeAmp : 0;
  const whipAt = [B.tongue, B.backOut, B.minerals[0], B.minerals[1], B.stopHQ, B.scrub, B.again].find((w) => f >= w && f < w + 5);
  const whip = whipAt === undefined ? 0 : (1 - (f - whipAt) / 5) ** 2 * 900;
  const freezeFrame = B.freeze - 1; // the hero pose, stopped dead
  const dialS = f >= B.dial && f < B.dialOut ? Math.min(sp(f, B.dial, {mass: 1, damping: 9}), interpolate(f, [B.dialOut - 8, B.dialOut], [1, 0], clamp)) : 0;
  const ph = interpolate(f, B.needle, [7, 2], {...clamp, easing: Easing.out(Easing.back(1.4))});
  // tongue close-up: the lemon touches the tip; later its shadow returns
  const lemonTouch = f < B.backOut ? interpolate(f, [B.tongue, B.lick], [-300, 480], {...clamp, easing: Easing.in(Easing.quad)}) : interpolate(f, [B.again + 30, B.end], [-560, -90], {...clamp, easing: Easing.inOut(Easing.quad)});
  const tongueSquish = f < B.backOut && f >= B.lick ? 40 * Math.max(0, 1 - (f - B.lick) / 16) : 0;
  return (
    <g transform={`translate(${sx + whip} ${sy})`}>
      <defs>
        <marker id="lArrow" viewBox="0 0 10 10" refX={5} refY={5} markerWidth={4} markerHeight={4} orient="auto-start-reverse">
          <path d="M 0 0 L 10 5 L 0 10 z" fill="#FFFFFF" stroke={X.ink} strokeWidth={1} />
        </marker>
        <linearGradient id="lAcid" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FFF4A8" stopOpacity={0.6} />
          <stop offset="1" stopColor="#E0B92E" stopOpacity={0.4} />
        </linearGradient>
        <filter id="lGray">
          <feColorMatrix type="saturate" values="0.15" />
        </filter>
      </defs>
      <ShadeDefs />
      <SoftShadeDefs />
      {inTongue && (
        <g>
          <Cavity />
          <TongueFace f={f} squish={tongueSquish} sweat={f >= B.again} face={f >= B.again ? {eyes: 'wide', brows: 'worried', mouth: 'o', look: [0, -30], talk: talkOf(f, 'tongue')} : f >= B.lick ? {eyes: 'squeeze', brows: 'worried', mouth: 'yell', talk: talkOf(f, 'tongue')} : {eyes: 'wide', brows: 'worried', mouth: 'o', look: [0, -30]}} />
          <Lemon x={540} y={lemonTouch} s={1.1} f={f} />
          {f >= B.again && <ellipse cx={540} cy={700} rx={interpolate(f, [B.again + 30, B.end], [120, 420], clamp)} ry={60} fill="#000" opacity={0.25} />}
        </g>
      )}
      {inHQ && <BrainRoom f={f} />}
      {inScrub && <Scrub f={f} />}
      {inMinerals && <Minerals f={f} />}
      {!inTongue && !inHQ && !inScrub && !inMinerals && (
        <g>
          <Cavity />
          <g filter={inFreeze ? 'url(#lGray)' : undefined} transform={`translate(540 ${cy}) scale(${punch}) translate(-540 ${-cy})`}>
            <Mouth f={inFreeze ? freezeFrame : f} />
          </g>
          {inFreeze && <Big text="STOP!" x={540} y={700} size={200} color={X.red} s={sp(f, B.freeze, {mass: 1, damping: 7})} stroke={22} rot={-8} />}
          {dialS > 0 && (
            <g transform={`translate(540 430) scale(${dialS}) translate(-540 -430)`}>
              <rect x={240} y={150} width={600} height={420} rx={40} fill="#24110F" stroke={X.ink} strokeWidth={9} opacity={0.92} />
              <PhDial x={540} y={420} ph={ph} f={f} />
            </g>
          )}
          {dialS > 0 && f >= B.needle[1] && <Big text="Enamel softens below pH 5.5" x={540} y={660} size={60} color="#FFFFFF" s={sp(f, B.needle[1])} stroke={10} />}
          <RuleCards f={f} />
          <Quiz f={f} />
        </g>
      )}
      <EndCard f={f} />
    </g>
  );
};

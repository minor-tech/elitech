import React from 'react';
import {Easing, interpolate, random, spring, useCurrentFrame} from 'remotion';
import {FPS, SPRING, clamp, fontFamily} from '../theme';
import {CAPTION_FONT, X} from '../enamelv3/style';
import {Googly, Noodle} from '../gap/Props';
import type {Face} from '../gap/Props';
import {L, TOTAL_FRAMES, dialogue} from '../audio/matatuDialogue';
import timings from '../audio/matatuTimings.json';

const sp = (f: number, at: number, cfg = SPRING) => spring({frame: f - at, fps: FPS, config: cfg});
const T = timings as unknown as Record<string, {mouth: number[]}>;
export const talkOf = (f: number, who: string) => {
  for (const l of dialogue) {
    if (l.character !== who) continue;
    const m = T[l.id]?.mouth;
    if (m && f >= l.fromFrame && f < l.fromFrame + m.length) return ((m[f - l.fromFrame] ?? 0) * 2 + (m[f - l.fromFrame - 1] ?? 0)) / 3;
  }
  return 0;
};
const INK = X.ink;

// ======================================================================= beats (from the voice timeline)
export const B = (() => {
  const body1 = L('letout').from - 8;
  const pothole1 = L('oof').from - 26;
  const body2 = L('oof').from - 8;
  const cabin2 = L('shaking').from - 10;
  const body3 = L('gas').from - 10;
  const cabin3 = L('oneminute').from - 10;
  const body4 = L('wait').from - 10;
  const cabin4 = L('holdon').from - 8;
  const jump = L('holdon').to + 2;
  const body5 = L('never').from - 6;
  const burst = L('cant').to + 2;
  const cabin5 = L('stopnow').from - 52;
  return {
    card: [0, 40] as const,
    slaps: [L('nostop').from - 6, L('nostop').from + 2] as const,
    body1,
    knocks: [L('letout').from - 4, L('letout').from + 8, L('openup').from, L('openup').from + 10, L('openup').from + 20] as const,
    pothole1,
    hit1: pothole1 + 6,
    body2,
    cabin2,
    body3,
    scan: [L('solid').from - 8, L('solid').from + 6] as const,
    stamp: L('solid').from + 8,
    cabin3,
    musicUp: L('walk').to + 2,
    body4,
    calm: [L('wait').from, L('wave').to] as const,
    cabin4,
    jump,
    land: jump + 22,
    body5,
    burst,
    cabin5,
    turn: cabin5 + 6,
    end: L('sasa').to + 8,
    total: TOTAL_FRAMES,
  };
})();

type Shot = 'cabin' | 'body';
const SHOTS: [number, Shot][] = [
  [0, 'cabin'],
  [B.body1, 'body'],
  [B.pothole1, 'cabin'],
  [B.body2, 'body'],
  [B.cabin2, 'cabin'],
  [B.body3, 'body'],
  [B.cabin3, 'cabin'],
  [B.body4, 'body'],
  [B.cabin4, 'cabin'],
  [B.body5, 'body'],
  [B.cabin5, 'cabin'],
];
export const shotAt = (f: number): Shot => {
  let s: Shot = 'cabin';
  for (const [at, k] of SHOTS) if (f >= at) s = k;
  return s;
};
export const CUTS = SHOTS.map(([at]) => at).filter((a) => a > 0);
export const HOLDS: [number, number][] = [
  [B.hit1, 3],
  [B.land, 3],
  [B.burst, 3],
];
export const held = (f: number) => {
  for (const [at, n] of HOLDS) if (f >= at && f < at + n) return at;
  return f;
};

// ======================================================================= people
type Pose = {arms: 'lap' | 'belly' | 'beg' | 'nose' | 'rail' | 'slap' | 'point' | 'cross'};
const Person: React.FC<{
  x: number;
  y: number; // seat height (or floor for standing)
  s?: number;
  skin: string;
  shirt: string;
  pants: string;
  stand?: boolean;
  wide?: number;
  face: Face;
  pose: Pose;
  hat?: 'wrap' | 'hair' | 'cap';
  lean?: number;
  f: number;
  shake?: number;
  sweat?: boolean;
  blush?: boolean;
}> = ({x, y, s = 1, skin, shirt, pants, stand = false, wide = 1, face, pose, hat, lean = 0, f, shake = 0, sweat, blush}) => {
  const jx = shake ? Math.sin(f * 2.1) * shake : 0;
  const tw = 190 * wide;
  const torsoTop = stand ? -560 : -330;
  const torsoBot = stand ? -280 : -40;
  const hy = torsoTop - 95;
  const shoulderY = torsoTop + 40;
  const L0: [number, number] = [-tw / 2 + 10, shoulderY];
  const R0: [number, number] = [tw / 2 - 10, shoulderY];
  const hands = (): [[number, number], [number, number]] => {
    switch (pose.arms) {
      case 'belly':
        return [
          [-30, torsoBot - 60],
          [30, torsoBot - 50],
        ];
      case 'beg':
        return [
          [-40, torsoTop + 20],
          [40, torsoTop + 20],
        ];
      case 'nose':
        return [
          [-tw / 2 - 30, torsoBot - 30],
          [8, hy + 18],
        ];
      case 'rail':
        return [
          [-tw / 2 - 40, torsoBot - 10],
          [tw / 2 + 10, -820],
        ];
      case 'slap':
        return [
          [-tw / 2 - 60, torsoTop - 120],
          [tw / 2 + 10, -820],
        ];
      case 'point':
        return [
          [-tw / 2 - 170, torsoTop - 40],
          [tw / 2 + 10, -820],
        ];
      case 'cross':
        return [
          [tw / 4, torsoTop + 90],
          [-tw / 4, torsoTop + 100],
        ];
      default:
        return [
          [-tw / 2 + 10, torsoBot + 10],
          [tw / 2 - 10, torsoBot + 10],
        ];
    }
  };
  const [hl, hr] = hands();
  return (
    <g transform={`translate(${x + jx} ${y}) scale(${s}) rotate(${lean} 0 ${torsoBot})`}>
      {/* legs */}
      {stand ? (
        <g>
          <rect x={-tw / 2 + 14} y={torsoBot - 10} width={tw / 2 - 18} height={290} rx={26} fill={pants} stroke={INK} strokeWidth={8} />
          <rect x={4} y={torsoBot - 10} width={tw / 2 - 18} height={290} rx={26} fill={pants} stroke={INK} strokeWidth={8} />
          <ellipse cx={-tw / 4 - 6} cy={torsoBot + 280} rx={54} ry={24} fill="#2B2B2B" stroke={INK} strokeWidth={7} />
          <ellipse cx={tw / 4 + 6} cy={torsoBot + 280} rx={54} ry={24} fill="#2B2B2B" stroke={INK} strokeWidth={7} />
        </g>
      ) : (
        <g>
          <rect x={-tw / 2 + 8} y={-70} width={tw / 2 - 12} height={240} rx={26} fill={pants} stroke={INK} strokeWidth={8} />
          <rect x={4} y={-70} width={tw / 2 - 12} height={240} rx={26} fill={pants} stroke={INK} strokeWidth={8} />
          <ellipse cx={-tw / 4} cy={176} rx={56} ry={24} fill="#2B2B2B" stroke={INK} strokeWidth={7} />
          <ellipse cx={tw / 4} cy={176} rx={56} ry={24} fill="#2B2B2B" stroke={INK} strokeWidth={7} />
        </g>
      )}
      {/* torso */}
      <rect x={-tw / 2} y={torsoTop} width={tw} height={torsoBot - torsoTop + 30} rx={60 * wide} fill={shirt} stroke={INK} strokeWidth={8} />
      <path d={`M ${-tw / 2 + 30} ${torsoTop + 30} Q ${-tw / 2 + 20} ${(torsoTop + torsoBot) / 2} ${-tw / 2 + 36} ${torsoBot}`} stroke="#FFFFFF" strokeWidth={10} fill="none" opacity={0.3} strokeLinecap="round" />
      {/* head */}
      <rect x={-26} y={hy + 70} width={52} height={50} fill={skin} stroke={INK} strokeWidth={7} />
      <circle cx={0} cy={hy} r={95} fill={skin} stroke={INK} strokeWidth={8} />
      {hat === 'hair' && <path d={`M -90 ${hy - 34} C -96 ${hy - 120}, 96 ${hy - 120}, 90 ${hy - 34} C 70 ${hy - 70}, -70 ${hy - 70}, -90 ${hy - 34} Z`} fill="#1A1A1A" />}
      {hat === 'wrap' && (
        <g>
          <path d={`M -108 ${hy - 20} C -120 ${hy - 190}, 120 ${hy - 190}, 108 ${hy - 20} C 60 ${hy - 50}, -60 ${hy - 50}, -108 ${hy - 20} Z`} fill="#E8562A" stroke={INK} strokeWidth={8} />
          {[-60, -20, 20, 60].map((dx) => (
            <circle key={dx} cx={dx} cy={hy - 100 + Math.abs(dx) * 0.3} r={11} fill="#FFD23A" />
          ))}
          <path d={`M -100 ${hy - 46} C -40 ${hy - 70}, 40 ${hy - 70}, 100 ${hy - 46}`} stroke="#2A9D8F" strokeWidth={14} fill="none" />
          <ellipse cx={40} cy={hy - 165} rx={60} ry={34} fill="#E8562A" stroke={INK} strokeWidth={7} transform={`rotate(-20 40 ${hy - 165})`} />
          <circle cx={-98} cy={hy + 20} r={14} fill={X.gold} stroke={INK} strokeWidth={4} />
          <circle cx={98} cy={hy + 20} r={14} fill={X.gold} stroke={INK} strokeWidth={4} />
        </g>
      )}
      {hat === 'cap' && (
        <g>
          <path d={`M -96 ${hy - 30} C -100 ${hy - 140}, 100 ${hy - 140}, 96 ${hy - 30} Z`} fill="#E8202A" stroke={INK} strokeWidth={8} />
          <path d={`M 96 ${hy - 34} L 180 ${hy - 22} Q 190 ${hy - 6} 170 ${hy - 4} L 92 ${hy - 14} Z`} fill="#B81A22" stroke={INK} strokeWidth={7} />
          <circle cx={0} cy={hy - 118} r={10} fill="#B81A22" stroke={INK} strokeWidth={4} />
        </g>
      )}
      {blush && (
        <g opacity={0.6}>
          <ellipse cx={-56} cy={hy + 36} rx={22} ry={12} fill="#FF6B6B" />
          <ellipse cx={56} cy={hy + 36} rx={22} ry={12} fill="#FF6B6B" />
        </g>
      )}
      <Googly x={0} y={hy + 6} s={0.82} {...face} />
      {sweat &&
        [0, 1].map((i) => {
          const t = ((f + i * 13) % 26) / 26;
          return <path key={i} transform={`translate(${i ? 84 : -88} ${hy - 30 + t * 70})`} d="M 0 -22 C 9 -8, 15 0, 15 7 A 15 15 0 0 1 -15 7 C -15 0, -9 -8, 0 -22 Z" fill="#9ED8FF" stroke={INK} strokeWidth={4} opacity={1 - t * 0.5} />;
        })}
      {/* arms on top */}
      <Noodle d={`M ${L0[0]} ${L0[1]} Q ${(L0[0] + hl[0]) / 2 - 40} ${(L0[1] + hl[1]) / 2} ${hl[0]} ${hl[1]}`} hand={hl} />
      <Noodle d={`M ${R0[0]} ${R0[1]} Q ${(R0[0] + hr[0]) / 2 + 40} ${(R0[1] + hr[1]) / 2} ${hr[0]} ${hr[1]}`} hand={hr} />
    </g>
  );
};

// ======================================================================= the matatu cabin
const Cabin: React.FC<{f: number}> = ({f}) => {
  // pothole 1: a short jolt; pothole 2: slow-motion launch, then slam
  const jolt1 = f >= B.pothole1 && f < B.pothole1 + 20 ? Math.sin(((f - B.pothole1) / 20) * Math.PI) * -70 : 0;
  const air = f >= B.jump && f < B.land ? Math.sin(((f - B.jump) / (B.land - B.jump)) * Math.PI) * -150 : 0;
  const body = jolt1 + air;
  const rumble = Math.sin(f * 1.7) * 3 + Math.sin(f * 0.6) * 2;
  const ending = f >= B.cabin5;
  const silent = f >= B.cabin5;
  const beat = silent ? 0 : Math.max(0, Math.sin(f * 0.52)) ** 4;
  // who is looking at whom
  const turn = ending ? sp(f, B.turn, {mass: 1, damping: 18}) : 0;
  const kevoPose: Pose = ending ? {arms: 'lap'} : f >= L('oneminute').from - 4 && f < L('walk').to ? {arms: 'beg'} : f >= L('please').from - 4 && f < L('please').to ? {arms: 'beg'} : {arms: 'belly'};
  const kevoFace: Face = ending
    ? {eyes: 'half', brows: 'worried', mouth: 'flat', look: [0, 6]}
    : f >= B.jump - 6 && f < B.land + 10
      ? {eyes: 'wide', brows: 'worried', mouth: 'o', look: [0, -20]}
      : f >= L('nothing').from - 2 && f < L('nothing').to + 6
        ? {eyes: 'half', brows: 'worried', mouth: 'flat', look: [-16, 0]}
        : {eyes: 'squeeze', brows: 'worried', mouth: 'yell', look: [0, 0]};
  const condAngry = f < B.cabin5;
  const condPose: Pose = f >= B.slaps[0] && f < B.slaps[0] + 30 ? {arms: 'slap'} : f >= L('walk').from - 4 && f < L('walk').to + 4 ? {arms: 'point'} : ending && f < L('sasa').from - 4 ? {arms: 'nose'} : f >= L('sasa').from - 4 ? {arms: 'slap'} : {arms: 'rail'};
  const condFace: Face = ending
    ? f >= L('sasa').from - 4
      ? {eyes: 'squeeze', brows: 'angry', mouth: 'yell', look: [0, 0]}
      : {eyes: 'wide', brows: 'worried', mouth: 'o', look: [-26, 10]}
    : {eyes: 'open', brows: 'angry', mouth: condAngry ? 'yell' : 'flat', look: [-22, 6]};
  const mamaFace: Face = ending ? {eyes: 'wide', brows: 'worried', mouth: 'o', look: [26 * turn, 8]} : f >= L('shaking').from - 6 && f < L('nothing').to + 8 ? {eyes: 'half', brows: 'angry', mouth: 'flat', look: [24, 4]} : {eyes: 'half', brows: 'none', mouth: 'smile', look: [10, 0]};
  const kevoShake = ending ? 0 : f >= B.cabin2 && f < B.body3 ? 7 : 3;
  const streetX = (f * 22) % 360;
  return (
    <g>
      {/* night outside the window, streaming past */}
      <rect x={-60} y={-60} width={1200} height={2100} fill="#1B1430" />
      <g transform={`translate(0 ${body * 0.3 + rumble * 0.5})`}>
        <rect x={0} y={330} width={1080} height={460} fill="#0E1838" />
        {Array.from({length: 14}).map((_, i) => {
          const x = ((i * 157 - f * (silent ? 0 : 9)) % 1300 + 1300) % 1300 - 110;
          return <circle key={i} cx={x} cy={430 + (i % 4) * 70} r={8 + (i % 3) * 6} fill={['#FFD36B', '#FF7AC6', '#7AD8FF', '#FFFFFF'][i % 4]} opacity={0.55} />;
        })}
        {[0, 1, 2, 3, 4].map((i) => {
          const x = ((i * 360 - streetX * (silent ? 0 : 1) * 3) % 1800 + 1800) % 1800 - 300;
          return (
            <g key={i}>
              <rect x={x} y={360} width={14} height={430} fill="#2B2F4A" />
              <ellipse cx={x + 7} cy={372} rx={36} ry={14} fill="#FFE9A8" opacity={0.9} />
            </g>
          );
        })}
      </g>
      <g transform={`translate(0 ${body + rumble})`}>
        {/* cabin wall with window frames */}
        <path d="M -60 -60 L 1140 -60 L 1140 330 L -60 330 Z" fill="#3B2350" stroke={INK} strokeWidth={8} />
        <path d="M -60 790 L 1140 790 L 1140 1500 L -60 1500 Z" fill="#3B2350" stroke={INK} strokeWidth={8} />
        {[-10, 360, 720, 1090].map((x, i) => (
          <rect key={i} x={x - 22} y={320} width={44} height={480} fill="#2A1840" stroke={INK} strokeWidth={6} />
        ))}
        {/* neon strip + speakers that thump with the music */}
        <rect x={-60} y={120} width={1200} height={34} fill="#FF3FB4" opacity={0.95} />
        <rect x={-60} y={120} width={1200} height={34} fill="#FF3FB4" opacity={0.35 + beat * 0.5} transform="scale(1 1)" filter="url(#mGlow)" />
        <rect x={-60} y={170} width={1200} height={14} fill="#39E6FF" opacity={0.9} />
        {[160, 920].map((x, i) => (
          <g key={i} transform={`translate(${x} 250) scale(${1 + beat * 0.08})`}>
            <rect x={-70} y={-50} width={140} height={100} rx={18} fill="#1A1A1A" stroke={INK} strokeWidth={6} />
            <circle r={34} fill="#333" stroke="#555" strokeWidth={6} />
            <circle r={12} fill="#666" />
          </g>
        ))}
        {/* TV with equalizer */}
        <g transform="translate(540 240)">
          <rect x={-130} y={-70} width={260} height={140} rx={14} fill="#0A0A0A" stroke={INK} strokeWidth={6} />
          {Array.from({length: 9}).map((_, i) => {
            const h = silent ? 4 : 10 + Math.abs(Math.sin(f * 0.4 + i * 1.3)) * 90 * (0.4 + beat * 0.6);
            return <rect key={i} x={-110 + i * 24} y={50 - h} width={16} height={h} fill={i % 2 ? '#39E6FF' : '#FF3FB4'} />;
          })}
        </g>
        {/* stickers */}
        <g transform="translate(330 400) rotate(-4)">
          <rect x={-150} y={-36} width={300} height={72} rx={12} fill="#FFE14F" stroke={INK} strokeWidth={6} />
          <text textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={42} fill={INK} y={4}>
            NO STOPPING!
          </text>
        </g>
        <g transform="translate(745 400) rotate(3)">
          <rect x={-170} y={-36} width={340} height={72} rx={12} fill="#1C1C1C" stroke="#39E6FF" strokeWidth={6} />
          <text textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={38} fill="#39E6FF" y={4}>
            TOWN ↔ KISUMU
          </text>
        </g>
        {/* overhead rail */}
        <rect x={-60} y={300} width={1200} height={20} rx={10} fill="#C0C6D0" stroke={INK} strokeWidth={5} />
        {/* bench seat */}
        <rect x={-60} y={980} width={1200} height={300} rx={40} fill="#C2213A" stroke={INK} strokeWidth={8} />
        {Array.from({length: 9}).map((_, i) => (
          <path key={i} d={`M ${i * 130} 1000 L ${i * 130 + 60} 1260`} stroke="#E04A60" strokeWidth={10} opacity={0.6} />
        ))}
        <rect x={-60} y={1240} width={1200} height={70} rx={20} fill="#9E1A2E" stroke={INK} strokeWidth={8} />
        <rect x={-60} y={1460} width={1200} height={600} fill="#24242B" stroke={INK} strokeWidth={8} />
        {/* passengers */}
        <Person
          x={300}
          y={1250}
          wide={1.45}
          skin="#8D5524"
          shirt="#E35FA8"
          pants="#6C2C7A"
          f={f}
          face={mamaFace}
          pose={{arms: ending ? 'nose' : 'cross'}}
          lean={ending ? 6 * turn : f >= L('shaking').from - 6 && f < L('nothing').to + 8 ? 8 : 0}
          hat="wrap"
        />
        <Person
          x={590}
          y={1250}
          skin="#6B4226"
          shirt="#3A86FF"
          pants="#2D3142"
          f={f}
          face={{...kevoFace, talk: talkOf(f, 'kevo')}}
          pose={kevoPose}
          shake={kevoShake}
          sweat={!ending || f < B.turn + 20}
          blush={ending}
          hat="hair"
        />
        <Person
          x={850}
          y={1470}
          stand
          skin="#5A3A22"
          shirt="#F2C230"
          pants="#1F4E79"
          f={f}
          face={{...condFace, talk: talkOf(f, 'conductor')}}
          pose={condPose}
          lean={ending ? 0 : -6}
          hat="cap"
        />
        {/* the reveal: stink rises from the seat (shown, not seen) */}
        {ending &&
          [0, 1, 2].map((i) => {
            const t = ((f - B.cabin5 + i * 12) % 40) / 40;
            return <path key={i} d={`M ${535 + i * 50} ${1150 - t * 260} q 20 -30 0 -60 q -20 -30 0 -60`} stroke="#8CD66B" strokeWidth={12} fill="none" strokeLinecap="round" opacity={(1 - t) * Math.min(1, (f - B.cabin5) / 12)} />;
          })}
      </g>
    </g>
  );
};

// ======================================================================= inside the body: the exit door and the mob
const Poop: React.FC<{x: number; y: number; s: number; face: Face; f: number; rot?: number; squash?: number; sign?: string}> = ({x, y, s, face, f, rot = 0, squash = 0, sign}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot + Math.sin(f * 0.4 + x) * 3}) scale(${s * (1 + squash * 0.25)} ${s * (1 - squash * 0.25)})`}>
    <ellipse cx={0} cy={40} rx={120} ry={56} fill="#8A5A2B" stroke={INK} strokeWidth={8} />
    <ellipse cx={0} cy={-14} rx={92} ry={48} fill="#9B6533" stroke={INK} strokeWidth={8} />
    <ellipse cx={0} cy={-60} rx={60} ry={36} fill="#A9703A" stroke={INK} strokeWidth={8} />
    <path d="M -6 -92 Q 10 -120 26 -104" stroke={INK} strokeWidth={8} fill="#A9703A" strokeLinecap="round" />
    <ellipse cx={-40} cy={-24} rx={22} ry={9} fill="#C8915A" opacity={0.8} />
    <Googly x={0} y={6} s={0.62} {...face} />
    {sign && (
      <g transform="translate(110 -70) rotate(10)">
        <rect x={-70} y={-34} width={140} height={68} rx={34} fill="#DDEFFF" stroke={INK} strokeWidth={6} />
        <text textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={40} fill="#3A6EA5" y={4}>
          {sign}
        </text>
      </g>
    )}
  </g>
);

const Body: React.FC<{f: number}> = ({f}) => {
  const DOOR: [number, number] = [540, 1180];
  const hitAt = [B.knocks[0], B.knocks[1], B.knocks[2], B.knocks[3], B.knocks[4], B.body2, B.body5].find((k) => f >= k && f < k + 8);
  const hit = hitAt === undefined ? 0 : 1 - (f - hitAt) / 8;
  const calm = f >= B.calm[0] && f < B.body5 ? interpolate(f, [B.calm[0], B.calm[0] + 24], [0, 1], clamp) : 0;
  const burst = f >= B.burst;
  const press = burst ? 0 : (1 - calm) * (0.5 + 0.5 * Math.abs(Math.sin(f * 0.25))) + hit;
  const angry: Face = {eyes: 'open', brows: 'angry', mouth: 'yell', look: [0, 20]};
  const mob: {x: number; y: number; s: number; rot: number}[] = [
    {x: 400, y: 640, s: 1.15, rot: -8},
    {x: 690, y: 630, s: 1.2, rot: 7},
    {x: 250, y: 860, s: 1.25, rot: -14},
    {x: 830, y: 850, s: 1.25, rot: 12},
    {x: 540, y: 820, s: 1.45, rot: 0},
  ];
  // the door: a round, puckered ring with a face; the pucker is its mouth
  const anusTalk = talkOf(f, 'anus');
  const strain = burst ? 0 : press;
  const open = burst ? sp(f, B.burst, {mass: 1, damping: 8}) : anusTalk * 0.25;
  const scanning = f >= B.scan[0] && f < B.scan[1];
  const tinyX = f >= B.body3 ? interpolate(f, [B.body3, B.body3 + 20], [1000, 760], {...clamp, easing: Easing.out(Easing.quad)}) : 900;
  const rejected = f >= B.stamp;
  return (
    <g>
      {/* fleshy tunnel */}
      <rect x={-60} y={-60} width={1200} height={2100} fill="#7A2E3A" />
      {Array.from({length: 7}).map((_, i) => (
        <path key={i} d={`M -60 ${120 + i * 190} Q 540 ${60 + i * 190 + Math.sin(f * 0.05 + i) * 20} 1140 ${120 + i * 190}`} stroke="#5E2230" strokeWidth={26} fill="none" opacity={0.55} />
      ))}
      <path d="M -60 -60 L 120 -60 C 60 600, 120 1100, 300 1300 L -60 1300 Z" fill="#94404F" opacity={0.6} />
      <path d="M 1140 -60 L 960 -60 C 1020 600, 960 1100, 780 1300 L 1140 1300 Z" fill="#94404F" opacity={0.6} />
      {/* the urge meter */}
      <g transform="translate(990 520)">
        <rect x={-40} y={-260} width={80} height={520} rx={40} fill="#2A1218" stroke={INK} strokeWidth={7} />
        <rect x={-28} y={248 - 496 * (0.35 + 0.6 * (1 - calm) * (burst ? 1 : Math.min(1, 0.55 + hit * 0.4 + (f > B.body5 ? 0.45 : 0))))} width={56} height={496 * (0.35 + 0.6 * (1 - calm) * (burst ? 1 : Math.min(1, 0.55 + hit * 0.4 + (f > B.body5 ? 0.45 : 0))))} rx={28} fill={calm > 0.5 ? '#5FD38A' : '#FF4545'} />
        <text y={300} textAnchor="middle" fontFamily={CAPTION_FONT} fontSize={40} fill="#FFFFFF">
          URGE
        </text>
      </g>
      {/* EXIT sign */}
      <g transform="translate(150 1260) rotate(-6)">
        <rect x={-110} y={-36} width={220} height={72} rx={12} fill="#0F6B3A" stroke={INK} strokeWidth={6} />
        <text textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={50} fill="#FFFFFF" y={4}>
          EXIT
        </text>
      </g>
      {/* the mob, piled on the door (not a queue: a crush) */}
      {mob.map((m, i) => {
        const dx = burst ? (DOOR[0] - m.x) * Math.min(1, (f - B.burst) / 10) : Math.sin(f * 0.3 + i * 1.7) * 10;
        const dy = burst ? Math.min(1, (f - B.burst) / 10) * (DOOR[1] + 400 - m.y) : press * 28 + calm * -60;
        const face: Face = calm > 0.5 ? {eyes: 'half', brows: 'none', mouth: 'flat', look: [0, -6]} : i === 0 ? {...angry, talk: talkOf(f, 'poop')} : {...angry, talk: i % 2 ? talkOf(f, 'poop') * 0.7 : 0};
        return <Poop key={i} x={m.x + dx} y={m.y + dy} s={m.s * (burst ? 1 - Math.min(0.8, (f - B.burst) / 14) : 1)} f={f} rot={m.rot} squash={hit * (i < 3 ? 1 : 0.5)} face={face} />;
      })}
      {/* the sneaky tiny one, in a "GAS" costume sign */}
      {f >= B.body3 && f < B.body4 && (
        <g>
          <Poop x={tinyX} y={rejected ? 1010 - Math.min(1, (f - B.stamp) / 8) * 300 : 1010} s={0.8} f={f} face={rejected ? {eyes: 'wide', brows: 'worried', mouth: 'o'} : {eyes: 'half', brows: 'proud', mouth: 'grin', talk: talkOf(f, 'tiny')}} sign="GAS" />
          {scanning && <rect x={tinyX - 110} y={900 + ((f - B.scan[0]) / (B.scan[1] - B.scan[0])) * 180} width={220} height={12} fill="#5FFF8A" opacity={0.8} />}
          {rejected && (
            <g transform={`translate(${tinyX} 860) rotate(-12) scale(${sp(f, B.stamp, {mass: 1, damping: 8})})`}>
              <rect x={-130} y={-50} width={260} height={100} rx={12} fill="none" stroke="#E8202A" strokeWidth={12} />
              <text textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={66} fill="#E8202A" y={6}>
                SOLID
              </text>
            </g>
          )}
        </g>
      )}
      {/* ANUS: the door */}
      <g transform={`translate(${DOOR[0]} ${DOOR[1]}) scale(${1 + strain * 0.05} ${1 - strain * 0.06})`}>
        <ellipse rx={250} ry={150} fill="#E77B8C" stroke={INK} strokeWidth={10} />
        <ellipse rx={200} ry={112} fill="#F29AA8" />
        <ellipse cx={-90} cy={-60} rx={50} ry={16} fill="#FFFFFF" opacity={0.4} />
        {burst ? (
          <ellipse cx={0} cy={30} rx={130 * open} ry={70 * open} fill="#3A0F18" stroke={INK} strokeWidth={8} />
        ) : (
          <g transform="translate(0 40)">
            {Array.from({length: 8}).map((_, i) => {
              const a = (i / 8) * Math.PI * 2;
              return <line key={i} x1={Math.cos(a) * (10 + open * 30)} y1={Math.sin(a) * (6 + open * 20)} x2={Math.cos(a) * 60} y2={Math.sin(a) * 34} stroke="#B84A5C" strokeWidth={8} strokeLinecap="round" />;
            })}
            <ellipse rx={8 + open * 40} ry={5 + open * 24} fill="#3A0F18" />
          </g>
        )}
        {/* face on the ring */}
        <Googly x={0} y={-44} s={0.7} eyes={burst ? 'wide' : strain > 0.9 ? 'squeeze' : calm > 0.5 ? 'half' : scanning ? 'half' : 'open'} brows={burst ? 'worried' : calm > 0.5 ? 'none' : 'worried'} mouth="flat" look={scanning ? [26, -8] : [0, -14]} />
        {/* sweat */}
        {!calm && [0, 1].map((i) => <path key={i} transform={`translate(${i ? 180 : -190} ${-60 + ((f + i * 11) % 22) * 3})`} d="M 0 -20 C 8 -8, 14 0, 14 6 A 14 14 0 0 1 -14 6 C -14 0, -8 -8, 0 -20 Z" fill="#9ED8FF" stroke={INK} strokeWidth={4} />)}
      </g>
      {/* hands holding the door shut (it's working hard) */}
      {!burst && (
        <g>
          <Noodle d={`M 250 ${DOOR[1] + 40} Q 200 ${DOOR[1] - 80} ${260 + strain * 10} ${DOOR[1] - 150}`} hand={[260 + strain * 10, DOOR[1] - 150]} />
          <Noodle d={`M 830 ${DOOR[1] + 40} Q 880 ${DOOR[1] - 80} ${820 - strain * 10} ${DOOR[1] - 150}`} hand={[820 - strain * 10, DOOR[1] - 150]} />
        </g>
      )}
    </g>
  );
};

// ======================================================================= overlays
export const Big: React.FC<{text: string; x: number; y: number; size: number; color: string; s: number; stroke?: number; rot?: number}> = ({text, x, y, size, color, s, stroke = 16, rot = 0}) =>
  s <= 0 ? null : (
    <text x={x} y={y} transform={`translate(${x} ${y}) scale(${s}) rotate(${rot}) skewX(-6) translate(${-x} ${-y})`} textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={size} fill={color} stroke={INK} strokeWidth={stroke} paintOrder="stroke">
      {text}
    </text>
  );
export const Bubble: React.FC<{text: string; f: number; from: number; to: number; x: number; y: number}> = ({text, f, from, to, x, y}) => {
  if (f < from || f > to) return null;
  const s = Math.min(sp(f, from, {mass: 1, damping: 9}), interpolate(f, [to - 6, to], [1, 0], clamp));
  return (
    <g transform={`translate(${x} ${y}) scale(${s}) rotate(-4)`}>
      <path d="M -230 -70 L 230 -70 Q 250 -70 250 -50 L 250 50 Q 250 70 230 70 L 90 70 L 130 130 L 30 70 L -230 70 Q -250 70 -250 50 L -250 -50 Q -250 -70 -230 -70 Z" fill="#FFFFFF" stroke={INK} strokeWidth={8} />
      <text textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={text.length > 14 ? 46 : 56} fill={X.red} y={4}>
        {text}
      </text>
    </g>
  );
};
export const Fact: React.FC<{text: string; f: number; from: number; to: number}> = ({text, f, from, to}) => {
  if (f < from || f > to) return null;
  const s = Math.min(sp(f, from), interpolate(f, [to - 8, to], [1, 0], clamp));
  return (
    <g transform={`translate(540 230) scale(${s})`}>
      <rect x={-500} y={-90} width={1000} height={180} rx={30} fill="#FFFFFF" stroke={INK} strokeWidth={9} />
      <rect x={-500} y={-90} width={180} height={180} rx={30} fill={X.gold} stroke={INK} strokeWidth={9} />
      <text x={-410} y={4} textAnchor="middle" dominantBaseline="middle" fontFamily={CAPTION_FONT} fontSize={46} fill={INK}>
        FACT
      </text>
      <text x={90} y={4} textAnchor="middle" dominantBaseline="middle" fontFamily={fontFamily} fontWeight={700} fontSize={text.length > 26 ? 50 : 60} fill={INK}>
        {text}
      </text>
    </g>
  );
};

// ======================================================================= root
export const MatatuScene: React.FC = () => {
  const f0 = useCurrentFrame();
  const f = held(f0);
  const shot = shotAt(f);
  const whipAt = CUTS.find((w) => f >= w && f < w + 4);
  const whip = whipAt === undefined ? 0 : (1 - (f - whipAt) / 4) ** 2 * 1000 * (shotAt(whipAt) === 'body' ? 1 : -1);
  const impact = [B.hit1, B.land, B.burst, B.body2].find((k) => f0 >= k && f0 < k + 8);
  const shakeAmp = impact !== undefined ? 18 * (1 - (f0 - impact) / 8) : 0;
  const sx = shakeAmp ? (random(`msx${f0}`) - 0.5) * 2 * shakeAmp : 0;
  const sy = shakeAmp ? (random(`msy${f0}`) - 0.5) * 2 * shakeAmp : 0;
  const flash = f0 === B.burst;
  // slow-motion feel on the big pothole: a slow push-in while airborne
  const slowZoom = f >= B.jump && f < B.land ? 1 + 0.06 * Math.sin(((f - B.jump) / (B.land - B.jump)) * Math.PI) : 1;
  const endZoom = f >= B.turn ? interpolate(f, [B.turn, B.turn + 60], [1, 1.06], {...clamp, easing: Easing.inOut(Easing.quad)}) : 1;
  const z = slowZoom * endZoom;
  return (
    <g transform={`translate(${sx + whip} ${sy})`}>
      <defs>
        <filter id="mGlow" x="-10%" y="-200%" width="120%" height="500%">
          <feGaussianBlur stdDeviation={10} />
        </filter>
      </defs>
      <g transform={`translate(${endZoom > 1 ? 600 : 540} ${endZoom > 1 ? 900 : 960}) scale(${z}) translate(${endZoom > 1 ? -600 : -540} ${endZoom > 1 ? -900 : -960})`}>
        {shot === 'cabin' ? (
          <g transform="translate(540 820) scale(1.32) translate(-540 -880)">
            <Cabin f={f} />
          </g>
        ) : (
          <g transform="translate(540 900) scale(1.12) translate(-540 -880)">
            <Body f={f} />
          </g>
        )}
      </g>
      {/* opening card */}
      {f < B.card[1] + 30 && (
        <g opacity={interpolate(f, [B.card[1] + 18, B.card[1] + 30], [1, 0], clamp)}>
          <g transform={`translate(540 520) scale(${sp(f, 2, {mass: 1, damping: 9})}) rotate(-3)`}>
            <rect x={-420} y={-110} width={840} height={220} rx={30} fill="#FFFFFF" stroke={INK} strokeWidth={10} />
            <rect x={-420} y={-110} width={840} height={56} rx={30} fill={X.red} stroke={INK} strokeWidth={10} />
            <Big text="11 PM. 3 HOURS TO GO." x={0} y={30} size={72} color={X.gold} s={1} />
          </g>
        </g>
      )}
      {/* Swahili flavour in speech bubbles (the voice says it in English) */}
      {shot === 'cabin' && <Bubble text="HAKUNA KUSIMAMA!" f={f} from={L('nostop').from} to={L('nostop').to + 14} x={760} y={480} />}
      {shot === 'cabin' && <Bubble text="SHIKA TU!" f={f} from={L('walk').from} to={L('walk').to + 14} x={760} y={480} />}
      {shot === 'cabin' && <Bubble text="SHIKILIA!" f={f} from={L('holdon').from} to={L('holdon').to + 10} x={760} y={480} />}
      {shot === 'cabin' && <Bubble text="SASA TUNASIMAMA!" f={f} from={L('sasa').from} to={B.end - 2} x={760} y={480} />}
      {shot === 'cabin' && f >= B.pothole1 - 10 && f < B.body2 && <Big text="POTHOLE!" x={540} y={1400} size={120} color={X.gold} s={sp(f, B.pothole1 - 10, {mass: 1, damping: 8})} rot={-6} />}
      {shot === 'cabin' && f >= B.jump - 12 && f < B.body5 && <Big text="BIGGEST POTHOLE IN KENYA" x={540} y={1400} size={76} color={X.gold} s={sp(f, B.jump - 12, {mass: 1, damping: 8})} rot={-4} />}
      {shot === 'body' && <Fact text="Your body can tell gas from solid" f={f} from={B.stamp + 4} to={B.body4 - 2} />}
      {shot === 'body' && <Fact text="Urges come in waves" f={f} from={B.calm[0] + 10} to={B.cabin4 - 2} />}
      {shot === 'body' && f >= B.burst && f < B.cabin5 && <Big text="DOOR BREACHED!" x={540} y={520} size={92} color={X.red} s={sp(f, B.burst + 2, {mass: 1, damping: 7})} rot={-8} />}
      {/* end card */}
      {f >= B.end && (
        <g>
          <rect x={-60} y={-60} width={1200} height={2100} fill="#000" opacity={0.45 * Math.min(1, (f - B.end) / 6)} />
          <Big text="URGES COME IN WAVES..." x={540} y={600} size={78} color="#FFFFFF" s={sp(f, B.end, {mass: 1, damping: 9})} />
          <Big text="POTHOLES DON'T CARE." x={540} y={740} size={92} color={X.gold} s={sp(f, B.end + 10, {mass: 1, damping: 8})} stroke={18} />
          <Big text="GO BEFORE YOU BOARD!" x={540} y={900} size={84} color="#FFFFFF" s={sp(f, B.end + 22, {mass: 1, damping: 8})} />
          <Big text="Has this happened to you? Comment" x={540} y={1080} size={50} color="#FFFFFF" s={Math.min(1, sp(f, B.end + 36))} stroke={10} />
        </g>
      )}
      {flash && <rect x={-100} y={-100} width={1300} height={2200} fill="#FFFFFF" />}
    </g>
  );
};

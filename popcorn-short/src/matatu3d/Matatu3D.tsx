import React from 'react';
import {AbsoluteFill, Img, interpolate, random, spring, staticFile, useCurrentFrame} from 'remotion';
import {FPS, SPRING, clamp, HEIGHT, WIDTH} from '../theme';
import {X} from '../enamelv3/style';
import {L} from '../audio/matatuDialogue';
import {B, Big, Bubble, CUTS, Fact, held, shotAt} from '../matatu/Scene';
import {Captions, MatatuSound} from '../matatu/MatatuShort';

const sp = (f: number, at: number, cfg = SPRING) => spring({frame: f - at, fps: FPS, config: cfg});
export const MATATU3D_FRAMES = B.total;

/** Blender renders every other frame ("on twos"), plus the first frame of each shot. */
const srcFrame = (f: number) => (f % 2 === 0 || shotAt(f - 1) !== shotAt(f) ? f : f - 1);
const pad = (n: number) => String(n).padStart(4, '0');

const Picture: React.FC = () => {
  const f0 = useCurrentFrame();
  const f = held(f0);
  const whipAt = CUTS.find((w) => f >= w && f < w + 4);
  const whip = whipAt === undefined ? 0 : (1 - (f - whipAt) / 4) ** 2 * 1000 * (shotAt(whipAt) === 'body' ? 1 : -1);
  const impact = [B.hit1, B.land, B.burst, B.body2].find((k) => f0 >= k && f0 < k + 8);
  const amp = impact !== undefined ? 22 * (1 - (f0 - impact) / 8) : 0;
  const sx = amp ? (random(`m3x${f0}`) - 0.5) * 2 * amp : 0;
  const sy = amp ? (random(`m3y${f0}`) - 0.5) * 2 * amp : 0;
  return (
    <AbsoluteFill style={{transform: `translate(${whip + sx}px, ${sy}px) scale(${amp ? 1.04 : 1})`}}>
      <Img src={staticFile(`assets/matatu3d/f${pad(srcFrame(f))}.jpg`)} style={{width: WIDTH, height: HEIGHT}} />
    </AbsoluteFill>
  );
};

const Overlays: React.FC = () => {
  const f0 = useCurrentFrame();
  const f = held(f0);
  const shot = shotAt(f);
  return (
    <svg width={WIDTH} height={HEIGHT} viewBox={`0 0 ${WIDTH} ${HEIGHT}`} style={{position: 'absolute', inset: 0}}>
      {f < B.card[1] + 30 && (
        <g opacity={interpolate(f, [B.card[1] + 18, B.card[1] + 30], [1, 0], clamp)}>
          <g transform={`translate(540 300) scale(${sp(f, 2, {mass: 1, damping: 9})}) rotate(-3)`}>
            <rect x={-420} y={-110} width={840} height={220} rx={30} fill="#FFFFFF" stroke={X.ink} strokeWidth={10} />
            <rect x={-420} y={-110} width={840} height={56} rx={30} fill={X.red} stroke={X.ink} strokeWidth={10} />
            <Big text="11 PM. 3 HOURS TO GO." x={0} y={30} size={72} color={X.gold} s={1} />
          </g>
        </g>
      )}
      {shot === 'cabin' && <Bubble text="HAKUNA KUSIMAMA!" f={f} from={L('nostop').from} to={L('nostop').to + 14} x={760} y={330} />}
      {shot === 'cabin' && <Bubble text="SHIKA TU!" f={f} from={L('walk').from} to={L('walk').to + 14} x={760} y={330} />}
      {shot === 'cabin' && <Bubble text="SHIKILIA!" f={f} from={L('holdon').from} to={L('holdon').to + 10} x={760} y={330} />}
      {shot === 'cabin' && <Bubble text="SASA TUNASIMAMA!" f={f} from={L('sasa').from} to={B.end - 2} x={760} y={330} />}
      {shot === 'cabin' && f >= B.pothole1 - 10 && f < B.body2 && <Big text="POTHOLE!" x={540} y={1380} size={130} color={X.gold} s={sp(f, B.pothole1 - 10, {mass: 1, damping: 8})} rot={-6} />}
      {shot === 'cabin' && f >= B.jump - 12 && f < B.body5 && <Big text="BIGGEST POTHOLE IN KENYA" x={540} y={1380} size={78} color={X.gold} s={sp(f, B.jump - 12, {mass: 1, damping: 8})} rot={-4} />}
      {shot === 'body' && <Fact text="Your body can tell gas from solid" f={f} from={B.stamp + 4} to={B.body4 - 2} />}
      {shot === 'body' && <Fact text="Urges come in waves" f={f} from={B.calm[0] + 10} to={B.cabin4 - 2} />}
      {shot === 'body' && f >= B.burst && f < B.cabin5 && <Big text="DOOR BREACHED!" x={540} y={260} size={96} color={X.red} s={sp(f, B.burst + 2, {mass: 1, damping: 7})} rot={-8} />}
      {f >= B.end && (
        <g>
          <rect x={-60} y={-60} width={1200} height={2100} fill="#000" opacity={0.45 * Math.min(1, (f - B.end) / 6)} />
          <Big text="URGES COME IN WAVES..." x={540} y={600} size={78} color="#FFFFFF" s={sp(f, B.end, {mass: 1, damping: 9})} />
          <Big text="POTHOLES DON'T CARE." x={540} y={740} size={92} color={X.gold} s={sp(f, B.end + 10, {mass: 1, damping: 8})} stroke={18} />
          <Big text="GO BEFORE YOU BOARD!" x={540} y={900} size={84} color="#FFFFFF" s={sp(f, B.end + 22, {mass: 1, damping: 8})} />
          <Big text="Has this happened to you? Comment" x={540} y={1080} size={50} color="#FFFFFF" s={Math.min(1, sp(f, B.end + 36))} stroke={10} />
        </g>
      )}
      {f0 === B.burst && <rect x={-100} y={-100} width={1300} height={2200} fill="#FFFFFF" />}
    </svg>
  );
};

/** The matatu short in glossy 3D (Blender picture + Remotion overlays, captions and sound). */
export const Matatu3D: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: '#1B1430'}}>
    <Picture />
    <Overlays />
    <MatatuSound />
    <Captions />
  </AbsoluteFill>
);

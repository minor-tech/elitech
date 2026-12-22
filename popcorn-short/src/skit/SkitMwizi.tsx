// "Huyu mama ni mwizi!": one uncut handheld take (Blender Cycles frames), finished to look like a phone recording.
import React from 'react';
import {AbsoluteFill, Html5Audio, Img, Sequence, random, staticFile, useCurrentFrame, interpolate, spring} from 'remotion';
import {loadFont} from '@remotion/fonts';
import script from './script.json';
import timing from './timing.json';

loadFont({family: 'Poppins', url: staticFile('fonts/poppins-latin-700-normal.woff2'), weight: '700'});
export const SKIT_FRAMES = timing.frames;
const T = timing.lines as unknown as Record<string, [number, number]>;
const a = (n: string) => staticFile(`assets/audio/skit/${n}.mp3`);

const Subs: React.FC<{f: number}> = ({f}) => {
  const t = f / 30;
  const l = script.lines.find((x) => t >= T[x.id][0] - 0.03 && t < T[x.id][1] + 0.12);
  if (!l) return null;
  // long lines are split where the actor breathes
  const parts = l.text.length > 34 ? l.text.split(/(?<=\.) /) : [l.text];
  const [s, e] = T[l.id];
  const total = l.text.length;
  let acc = 0;
  let cur = parts[parts.length - 1];
  for (const p of parts) { acc += p.length + 1; if ((t - s) / (e - s) <= acc / total) { cur = p; break; } }
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: 1395, textAlign: 'center'}}>
      <span style={{fontFamily: 'Poppins', fontWeight: 700, fontSize: 62, lineHeight: 1.3, color: l.who === 'man' ? '#fff' : '#FFE14D', WebkitTextStroke: '12px rgba(0,0,0,.92)', paintOrder: 'stroke fill', letterSpacing: '-.01em'}}>{cur}</span>
    </div>
  );
};

export const SkitMwizi: React.FC = () => {
  const f = useCurrentFrame();
  const k = Math.floor(f / 2) * 2;
  const cta = T.d8[0] * 30 + 8;
  const s = spring({frame: f - cta, fps: 30, config: {damping: 13, mass: 0.6}});
  // auto-exposure breathing + sensor noise + slight softness: what gives real phone footage away
  const ev = 1.04 + 0.025 * Math.sin(f / 37) + 0.02 * Math.sin(f / 13);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Img src={staticFile(`assets/skit/${String(k).padStart(4, '0')}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: `brightness(${ev}) contrast(1.05) saturate(1.08)`}} />
      <AbsoluteFill style={{opacity: 0.1, mixBlendMode: 'overlay', backgroundImage: `url(${staticFile('assets/night/grain.png')})`, backgroundPosition: `${random(`a${f}`) * 400}px ${random(`b${f}`) * 400}px`}} />
      <Subs f={f} />
      {f >= cta && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 185, display: 'flex', justifyContent: 'center', transform: `scale(${interpolate(s, [0, 1], [0.3, 1])}) rotate(-3deg)`, opacity: Math.min(1, s * 2)}}>
          <div style={{background: '#fff', borderRadius: 30, padding: '20px 44px', fontFamily: 'Poppins', fontWeight: 700, fontSize: 66, color: '#111', boxShadow: '0 16px 40px rgba(0,0,0,.35)'}}>Comment <span style={{color: '#C8102E'}}>SALON</span> 👇🏾</div>
        </div>
      )}
      {script.lines.map((l) => <Sequence key={l.id} from={Math.round(T[l.id][0] * 30)} layout="none"><Html5Audio src={a(l.id)} volume={1} /></Sequence>)}
      <Html5Audio src={a('street')} volume={0.5} />
      <Sequence from={Math.round((timing.flip + 0.75) * 30)} durationInFrames={48} layout="none"><Html5Audio src={a('x1')} volume={0.34} /></Sequence>
      <Sequence from={Math.round((T.d6[1] + 0.05) * 30)} durationInFrames={48} layout="none"><Html5Audio src={a('x2')} volume={0.26} /></Sequence>
    </AbsoluteFill>
  );
};

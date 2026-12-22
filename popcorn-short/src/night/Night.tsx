// "Same night, twice": the loss, the rewind, the same night with the agent. One story, cut to an acted voice.
// Picture: Blender sets (blender/night.py) + full-frame UI close-ups drawn here. Sound: scripts/night_sfx.py.
import React from 'react';
import {AbsoluteFill, Html5Audio, Img, Sequence, interpolate, random, spring, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';

const FPS = 30;
const F = 'Bricolage';
for (const w of ['600', '800']) loadFont({family: F, url: staticFile(`fonts/bricolage-grotesque-latin-${w}-normal.woff2`), weight: w});
const RED = '#FF4D3D';
const MINT = '#3DF5A0';
const INK = '#07090F';
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const sp = (f: number, damping = 14, mass = 0.5) => spring({frame: f, fps: FPS, config: {damping, mass, stiffness: 190}});
const ram = (f: number, a: number, b: number, x = 0, y = 1) => interpolate(f, [a, b], [x, y], cl);
const outQ = (t: number) => 1 - (1 - t) ** 3;

export type NWord = {w: string; s: number; e: number};
export type NVoice = Record<string, {dur: number; words: NWord[]}>;
export type NData = {
  id: string; cta: string; clock: string; clockLost: string; price: string; who: string; ask: string; lost: string;
  options: {img: string; name: string; price: string}[]; pickLabel: string; days: string[]; day: number; time: string;
  pay: string; shop: string; booked: string; missed: [string, string][]; frames: Record<string, number>; hl: string[];
};

// ------------------------------------------------------------------ timeline (gaps are part of the acting)
const GAP: Record<string, number> = {l1: 0.18, l2: 0.42, l3: 0.18, l4: 0.3, l5: 0.55, l6: 0.18, l7: 0.22, l8: 0.4, l9: 0.4, l10: 0.45, l11: 0.35, l12: 1.7};
export const timeline = (v: NVoice) => {
  let t = 0.12;
  const at: Record<string, {from: number; vo: number; end: number}> = {};
  Object.keys(GAP).forEach((k) => {
    const d = v[k]?.dur ?? 2;
    at[k] = {from: Math.round(t * FPS), vo: Math.round(t * FPS), end: 0};
    t += d + GAP[k];
    at[k].end = Math.round(t * FPS);
  });
  at.l1.from = 0;
  return {at, total: Math.round(t * FPS)};
};
/** frame (relative to the line's shot) when a word starting with `p` is spoken */
const wordAt = (v: NVoice, k: string, p: string, def: number) => {
  const digit: Record<string, string> = {four: '4', five: '5'}; // the transcriber writes numbers as digits
  const w = v[k]?.words.find((x) => { const t = x.w.toLowerCase().replace(/[^a-z0-9]/g, ''); return t.startsWith(p) || (digit[p] && (t === digit[p] || t === digit[p] + '00')); });
  return Math.round((w ? w.s : def) * FPS);
};

// ------------------------------------------------------------------ atoms
const Clip: React.FC<{d: NData; shot: string; f: number; len: number; rev?: boolean; zoom?: [number, number]; filter?: string}> = ({d, shot, f, len, rev, zoom = [1, 1.05], filter}) => {
  const n = d.frames[shot];
  const p = Math.min(n - 1, Math.max(0, len > n ? Math.floor((f / len) * n) : f));
  const k = Math.floor((rev ? n - 1 - Math.min(n - 1, f) : p) / 2) * 2;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: INK}}>
      <Img src={staticFile(`assets/night/${d.id}/${shot}/${String(k).padStart(4, '0')}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${interpolate(f, [0, len], zoom, cl)})`, filter}} />
    </AbsoluteFill>
  );
};
const Grade: React.FC<{f: number; win: boolean}> = ({f, win}) => (
  <AbsoluteFill style={{pointerEvents: 'none'}}>
    <AbsoluteFill style={{background: 'radial-gradient(120% 85% at 50% 42%, transparent 52%, rgba(2,3,10,.72) 100%)'}} />
    <AbsoluteFill style={{background: win ? 'linear-gradient(transparent 60%, rgba(0,30,20,.55))' : 'linear-gradient(transparent 58%, rgba(6,4,16,.72))'}} />
    <AbsoluteFill style={{opacity: 0.07, mixBlendMode: 'overlay', backgroundImage: `url(${staticFile('assets/night/grain.png')})`, backgroundPosition: `${random(`a${f}`) * 400}px ${random(`b${f}`) * 400}px`}} />
  </AbsoluteFill>
);
const Shake: React.FC<{f: number; at: number; amp?: number; children: React.ReactNode}> = ({f, at, amp = 26, children}) => {
  const k = f >= at && f < at + 11 ? amp * (1 - (f - at) / 11) ** 2 : 0;
  return <AbsoluteFill style={{transform: `translate(${(random(`x${f}`) - 0.5) * 2 * k}px, ${(random(`y${f}`) - 0.5) * 2 * k}px) scale(${1 + k / 700})`}}>{children}</AbsoluteFill>;
};
const Big: React.FC<{children: React.ReactNode; f: number; size: number; color?: string; top: number; from?: number; ls?: number; glow?: string}> = ({children, f, size, color = '#fff', top, from = 1.9, ls = -0.045, glow}) => {
  const t = outQ(ram(f, 0, 6));
  return f < 0 ? null : (
    <div style={{position: 'absolute', left: 0, right: 0, top, textAlign: 'center', fontFamily: F, fontWeight: 800, fontSize: size, lineHeight: 0.9, letterSpacing: `${ls}em`, color, opacity: ram(f, 0, 2), transform: `scale(${from + (1 - from) * t})`, filter: `blur(${(1 - t) * 14}px)`, textShadow: glow ? `0 0 90px ${glow}` : '0 10px 50px rgba(0,0,0,.6)'}}>{children}</div>
  );
};
const Face: React.FC<{img: string; s: number}> = ({img, s}) => <div style={{width: s, height: s, borderRadius: s, overflow: 'hidden', flex: 'none'}}><Img src={staticFile(img)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></div>;

// chat bubble, huge
const Bub: React.FC<{f: number; me?: boolean; children: React.ReactNode; w?: number; size?: number; style?: React.CSSProperties}> = ({f, me, children, w = 800, size = 62, style}) => {
  const s = sp(f, 13, 0.55);
  return f < 0 ? null : (
    <div style={{alignSelf: me ? 'flex-end' : 'flex-start', maxWidth: w, background: me ? 'linear-gradient(160deg,#12B76A,#07925A)' : '#1D2431', color: '#fff', borderRadius: 54, [me ? 'borderBottomRightRadius' : 'borderBottomLeftRadius']: 14, padding: '34px 44px', fontFamily: F, fontWeight: 600, fontSize: size, lineHeight: 1.12, letterSpacing: '-.02em', transform: `scale(${0.6 + 0.4 * s}) translateY(${(1 - s) * 80}px)`, transformOrigin: me ? 'right bottom' : 'left bottom', opacity: ram(f, 0, 4), boxShadow: '0 30px 80px rgba(0,0,0,.45)', ...style}}>{children}</div>
  );
};
const Stage: React.FC<{f: number; len: number; win: boolean; tilt?: [number, number]; children: React.ReactNode}> = ({f, len, win, tilt = [9, -7], children}) => (
  <AbsoluteFill style={{background: win ? 'radial-gradient(90% 60% at 50% 35%, #0B5B41 0%, #052A20 55%, #03130F 100%)' : 'radial-gradient(90% 60% at 50% 35%, #2B1330 0%, #120A20 55%, #06050D 100%)', perspective: 1500}}>
    <AbsoluteFill style={{transform: `rotateY(${interpolate(f, [0, len], tilt, cl)}deg) rotateX(${interpolate(f, [0, len], [5, 1], cl)}deg) scale(${interpolate(f, [0, len], [0.98, 1.06], cl)})`, transformStyle: 'preserve-3d'}}>{children}</AbsoluteFill>
  </AbsoluteFill>
);

// ------------------------------------------------------------------ shots
type S = {f: number; len: number; d: NData; v: NVoice};
const S1: React.FC<S> = ({f, len, d, v}) => {
  const hit = wordAt(v, 'l1', 'four', 2.6) + 4; // the money lands on the word
  const m = f - hit;
  if (m < 0)
    return (
      <Shake f={f} at={6} amp={9}>
        {/* snap in on the message the moment "a client" is said */}
        <AbsoluteFill style={{transform: `scale(${1 + 0.62 * sp(f - wordAt(v, 'l1', 'client', 2.1) + 3, 16)})`, transformOrigin: '54% 41%'}}><Clip d={d} shot="ring" f={f} len={d.frames.ring} zoom={[1.02, 1.1]} /></AbsoluteFill>
      </Shake>
    );
  const val = Number(d.price.replace(/\D/g, ''));
  return (
    <Shake f={m} at={0} amp={34}>
      <Clip d={d} shot="ring" f={hit + m} len={hit + 40} zoom={[1.3, 1.5]} filter="blur(26px) brightness(.45) saturate(1.3)" />
      <Big f={m} size={92} top={560} color="#FFD7B8">KSh</Big>
      <Big f={m} size={400} top={650} color="#fff" glow="rgba(255,120,60,.75)" ls={-0.065}>{Math.round(val * outQ(ram(m, 0, 12, 0.3, 1))).toLocaleString('en-US')}</Big>
      <div style={{position: 'absolute', left: 80, right: 80, top: 1080, transform: `translateY(${(1 - sp(m - 6)) * 240}px)`, opacity: ram(m, 6, 10), background: 'rgba(255,255,255,.95)', borderRadius: 48, padding: '34px 40px', display: 'flex', gap: 30, alignItems: 'center', boxShadow: '0 40px 90px rgba(0,0,0,.55)'}}>
        <Face img={d.options[0].img} s={118} />
        <div style={{fontFamily: F, color: '#0b0d12', letterSpacing: '-.02em'}}><div style={{fontWeight: 800, fontSize: 48}}>{d.who} <span style={{fontWeight: 600, fontSize: 32, color: '#8a90a0'}}>{d.clock}</span></div><div style={{fontWeight: 600, fontSize: 42, lineHeight: 1.1}}>{d.ask}</div></div>
      </div>
    </Shake>
  );
};
const S4: React.FC<S> = ({f, len, d}) => {
  const k = 14;
  return (
    <Shake f={f} at={k} amp={38}>
      <Stage f={f} len={len} win={false}>
        <div style={{position: 'absolute', left: 70, right: 70, top: 330, display: 'flex', flexDirection: 'column', gap: 26}}>
          <Bub f={30} size={54}>{d.ask}</Bub>
          <Bub f={f} size={66} style={{background: '#F4F5F7', color: '#0b0d12'}}>{d.lost}<div style={{fontSize: 34, color: '#8a90a0', marginTop: 8}}>{d.clockLost}</div></Bub>
        </div>
      </Stage>
      <Big f={f - k} size={250} top={985} color={RED} glow="rgba(255,60,40,.8)" ls={-0.06}>−{d.price}</Big>
      <div style={{position: 'absolute', left: 110, top: 1098, height: 15, width: 860 * outQ(ram(f, k + 7, k + 15)), background: '#fff', transform: 'rotate(-4deg)', borderRadius: 11}} />
    </Shake>
  );
};
const S5: React.FC<S> = ({f, len, d}) => {
  const run = Math.max(24, len - 16); // rewind fills the line, then snaps to the start
  const third = run / 3;
  const i = Math.min(2, Math.floor(f / third));
  const shot = ['street', 'asleep', 'ring'][i];
  const lf = Math.floor(((f - i * third) / third) * d.frames[shot]);
  const [h, m1] = d.clock.split(/[: ]/).map(Number);
  const m0 = Number(d.clockLost.split(/[: ]/)[1]);
  const mm = Math.round(interpolate(f, [0, run], [m0, m1], cl));
  const on = f < run;
  const jx = on ? (random(`j${Math.floor(f / 2)}`) - 0.5) * 60 : 0;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{transform: `translateX(${jx}px) scale(1.1) skewX(${jx / 18}deg)`, filter: on ? 'saturate(.35) contrast(1.35) hue-rotate(-12deg)' : 'none'}}><Clip d={d} shot={shot} f={on ? lf : 0} len={d.frames[shot]} rev={on} zoom={[1, 1]} />{!on && <Clip d={d} shot="ring" f={0} len={99} />}</AbsoluteFill>
      {on && [0, 1, 2, 3].map((b) => <div key={b} style={{position: 'absolute', left: 0, right: 0, top: ((random(`b${b}`) * 1920 - f * (38 + b * 17)) % 1920 + 1920) % 1920, height: 26 + b * 34, background: 'rgba(255,255,255,.17)', backdropFilter: 'blur(7px)', transform: `translateX(${(random(`q${f}${b}`) - 0.5) * 80}px)`}} />)}
      {on && <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(0,0,0,.28) 0 3px, transparent 3px 7px)'}} />}
      <div style={{position: 'absolute', left: 0, right: 0, top: 250, textAlign: 'center', fontFamily: F, fontWeight: 800, color: '#fff', letterSpacing: '-.05em', textShadow: on ? '7px 0 0 rgba(255,30,60,.75), -7px 0 0 rgba(0,220,255,.75)' : `0 0 80px ${MINT}`}}>
        <div style={{fontSize: 104, opacity: on ? (f % 8 < 5 ? 1 : 0.25) : 0}}>◀◀</div>
        <div style={{fontSize: 270, lineHeight: 0.95, transform: `scale(${on ? 1 : 1 + 0.16 * (1 - sp(f - run, 9))})`, color: on ? '#fff' : MINT}}>{h}:{String(mm).padStart(2, '0')}</div>
      </div>
    </AbsoluteFill>
  );
};
const S6: React.FC<S> = ({f, len, d, v}) => {
  const cut = Math.max(28, wordAt(v, 'l6', 'whatsapp', 2.2) - 3);
  if (f < cut) return <Clip d={d} shot="answer" f={f} len={Math.round(cut * 1.35)} zoom={[1, 1.04]} />;
  const g = f - cut;
  return (
    <Stage f={g} len={len - cut} win>
      <div style={{position: 'absolute', left: 60, right: 60, top: 420, display: 'flex', flexDirection: 'column', gap: 34}}>
        <Bub f={g + 20} size={64}>{d.ask}</Bub>
        {g < 9 ? <Bub f={g} me size={64}><span style={{letterSpacing: 10}}>{'•••'.slice(0, 1 + (Math.floor(g / 3) % 3))}</span></Bub> : <Bub f={g - 9} me size={72}>Hi {d.who}! Yes, we have Saturday. Here are your options 👇</Bub>}
      </div>
    </Stage>
  );
};
const S7: React.FC<S> = ({f, len, d, v}) => {
  const b = [0, wordAt(v, 'l7', d.hl[1], 1.6) - 4, wordAt(v, 'l7', d.hl[2], 2.5) - 6];
  const i = f >= b[2] ? 2 : f >= b[1] ? 1 : 0;
  const g = f - b[i];
  if (i < 2) {
    // three portraits fan out, then the chosen one fills the frame with its price
    return (
      <Stage f={f} len={len} win tilt={[12, -9]}>
        {d.options.map((o, k) => {
          const s = sp(f - k * 4, 12);
          const pick = i === 1 ? sp(g, 15) : 0;
          const me = k === 0;
          const x = [-250, 60, 330][k] * (1 - pick) + (me ? 0 : k === 1 ? 900 : 1300) * pick;
          return (
            <div key={k} style={{position: 'absolute', left: 540 - 290, top: 400, width: 580, borderRadius: 60, overflow: 'hidden', background: '#fff', boxShadow: '0 50px 120px rgba(0,0,0,.55)', zIndex: me ? 5 : 3 - k, transform: `translate3d(${x}px, ${(1 - s) * 1200 + [40, -70, 90][k] * (1 - pick)}px, ${me ? 80 + pick * 120 : -k * 90}px) rotate(${[-8, 2, 9][k] * (1 - pick)}deg) scale(${1 + (me ? pick * 0.24 : 0)})`}}>
              <Img src={staticFile(o.img)} style={{width: 580, height: 560, objectFit: 'cover', display: 'block'}} />
              <div style={{padding: '22px 34px 30px', fontFamily: F, letterSpacing: '-.03em', color: '#0b0d12'}}><div style={{fontWeight: 800, fontSize: 50}}>{o.name}</div>{me && i === 1 ? <div style={{fontWeight: 800, fontSize: 78, lineHeight: 1, color: '#07925A', transform: `scale(${0.7 + 0.3 * sp(g - 2, 8)})`, transformOrigin: 'left'}}>{o.price}</div> : <div style={{fontWeight: 600, fontSize: 40, color: '#6b7280'}}>{o.price}</div>}</div>
            </div>
          );
        })}
      </Stage>
    );
  }
  const tap = wordAt(v, 'l7', d.hl[3], 3.1) - b[2];
  const p = sp(g - tap, 9);
  return (
    <Stage f={f} len={len} win tilt={[12, -9]}>
      <div style={{position: 'absolute', left: 60, right: 60, top: 480, background: '#fff', borderRadius: 64, padding: 50, fontFamily: F, letterSpacing: '-.03em', color: '#0b0d12', transform: `scale(${0.8 + 0.2 * sp(g, 14)})`, opacity: ram(g, 0, 3), boxShadow: '0 50px 120px rgba(0,0,0,.55)'}}>
        <div style={{fontWeight: 800, fontSize: 64, marginBottom: 34}}>Free this week</div>
        <div style={{display: 'flex', gap: 18}}>
          {d.days.map((x, k) => {
            const on = k === d.day && g >= tap;
            return <div key={k} style={{flex: 1, height: 230, borderRadius: 38, background: on ? '#07925A' : k === d.day ? '#D9F7E7' : '#EEF0F3', color: on ? '#fff' : k === d.day ? '#07925A' : '#B3B9C4', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', transform: `scale(${on ? 1 + 0.18 * Math.max(0, 1 - Math.abs(p - 1)) * 0.8 : 1})`, textDecoration: k === d.day ? 'none' : 'line-through'}}><span style={{fontWeight: 600, fontSize: 40}}>{x.split(' ')[0]}</span><span style={{fontWeight: 800, fontSize: 84, lineHeight: 1}}>{x.split(' ')[1]}</span></div>;
          })}
        </div>
        <div style={{marginTop: 34, borderRadius: 38, padding: '30px 0', textAlign: 'center', fontWeight: 800, fontSize: 78, background: g >= tap ? '#0b0d12' : '#EEF0F3', color: g >= tap ? '#fff' : '#B3B9C4'}}>{d.time}</div>
      </div>
      <div style={{position: 'absolute', left: 690 + (1 - outQ(ram(g, 0, tap))) * 330, top: 830 + (1 - outQ(ram(g, 0, tap))) * 620, fontSize: 190, transform: `scale(${g >= tap - 1 && g < tap + 4 ? 0.82 : 1}) rotate(-14deg)`, filter: 'drop-shadow(0 24px 30px rgba(0,0,0,.4))'}}>👆🏾</div>
    </Stage>
  );
};
const S8: React.FC<S> = ({f, len, d, v}) => {
  const paid = wordAt(v, 'l8', 'paid', 3.4);
  const ask = Math.max(2, wordAt(v, 'l8', 'five', 1.7) - 5);
  const pin = Math.max(0, Math.min(4, Math.floor((f - ask - 8) / Math.max(2, (paid - ask - 12) / 4))));
  const g = f - paid;
  return (
    <Shake f={f} at={paid} amp={30}>
      <Stage f={f} len={len} win tilt={[-10, 8]}>
        <div style={{position: 'absolute', left: 60, right: 60, top: 300, display: 'flex', flexDirection: 'column'}}><Bub f={f} me size={62} w={900}>To hold your chair, a small deposit 👇</Bub></div>
        {f >= ask && (
          <div style={{position: 'absolute', left: 90, right: 90, top: 640, borderRadius: 64, overflow: 'hidden', background: '#fff', fontFamily: F, letterSpacing: '-.03em', color: '#0b0d12', transform: `translateY(${(1 - sp(f - ask, 13)) * 900}px)`, boxShadow: '0 50px 120px rgba(0,0,0,.55)'}}>
            <div style={{background: '#2FA84F', color: '#fff', fontWeight: 800, fontSize: 60, padding: '30px 50px'}}>M-PESA</div>
            <div style={{padding: '40px 50px 52px'}}>
              <div style={{fontWeight: 600, fontSize: 46, color: '#6b7280'}}>Pay {d.shop}</div>
              <div style={{fontWeight: 800, fontSize: 170, lineHeight: 1, letterSpacing: '-.06em'}}>{d.pay}</div>
              <div style={{display: 'flex', gap: 26, marginTop: 34}}>{[0, 1, 2, 3].map((k) => <div key={k} style={{flex: 1, height: 128, borderRadius: 32, border: `7px solid ${k < pin ? '#2FA84F' : '#DfE3E8'}`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><div style={{width: 44, height: 44, borderRadius: 44, background: '#0b0d12', transform: `scale(${k < pin ? 1 : 0})`}} /></div>)}</div>
            </div>
          </div>
        )}
      </Stage>
      {g >= 0 && <AbsoluteFill style={{background: 'rgba(3,40,26,.62)'}} />}
      <div style={{position: 'absolute', inset: 0, transform: 'rotate(-7deg)'}}><Big f={g} size={430} top={730} color={MINT} from={2.6} glow="rgba(61,245,160,.8)" ls={-0.07}>PAID</Big></div>
    </Shake>
  );
};
const S10: React.FC<S> = ({f, len, d}) => (
  <AbsoluteFill>
    <Clip d={d} shot="morning" f={f} len={len} zoom={[1, 1.06]} filter="saturate(1.12) contrast(1.04)" />
    <AbsoluteFill style={{background: 'linear-gradient(#FFB56B 0%, #FFE0AE 38%, #fff 62%)', mixBlendMode: 'multiply'}} />
    <AbsoluteFill style={{background: 'radial-gradient(60% 30% at 82% 4%, rgba(255,240,190,.95), transparent)'}} />
    <AbsoluteFill style={{background: `rgba(255,236,190,${ram(f, 0, 9, 0.95, 0)})`}} />
    <div style={{position: 'absolute', left: 70, top: 220, background: '#fff', borderRadius: 52, padding: '34px 48px', fontFamily: F, letterSpacing: '-.04em', color: '#0b0d12', transform: `translateY(${(1 - sp(f - 14, 11)) * -420}px) rotate(-3deg)`, boxShadow: '0 40px 90px rgba(30,20,0,.35)'}}>
      <div style={{fontWeight: 600, fontSize: 44, color: '#6b7280'}}>{d.booked}</div><div style={{fontWeight: 800, fontSize: 128, lineHeight: 0.95, color: '#07925A'}}>BOOKED ✓</div>
    </div>
  </AbsoluteFill>
);
const S11: React.FC<S> = ({f, len, d}) => (
  <AbsoluteFill style={{background: 'radial-gradient(90% 60% at 50% 45%, #331022 0%, #130818 60%, #06050D 100%)', perspective: 1300}}>
    <AbsoluteFill style={{transform: `rotateX(24deg) rotateZ(-5deg) translateY(${interpolate(f, [0, len], [260, -330])}px) scale(1.12)`}}>
      {[...d.missed, ...d.missed].map(([t, m], i) => {
        const s = sp(f - i * 2.2, 13);
        return f < i * 2.2 ? null : (
          <div key={i} style={{position: 'absolute', left: i % 2 ? 250 : 20, top: 90 + i * 178, width: 800, background: 'rgba(255,255,255,.95)', borderRadius: 42, padding: '24px 34px', fontFamily: F, letterSpacing: '-.03em', color: '#0b0d12', transform: `scale(${0.5 + 0.5 * s})`, opacity: s, boxShadow: '0 30px 60px rgba(0,0,0,.45)', display: 'flex', alignItems: 'center', gap: 24}}>
            <div style={{width: 24, height: 24, borderRadius: 24, background: RED, flex: 'none'}} />
            <div style={{fontWeight: 800, fontSize: 46, flex: 1, whiteSpace: 'nowrap', overflow: 'hidden'}}>{m}</div><div style={{fontWeight: 600, fontSize: 32, color: '#8a90a0'}}>{t}</div>
          </div>
        );
      })}
    </AbsoluteFill>
    <AbsoluteFill style={{background: 'linear-gradient(rgba(6,5,13,.85), transparent 26%, transparent 55%, rgba(6,5,13,.95) 82%)'}} />
  </AbsoluteFill>
);
const S12: React.FC<S> = ({f, len, d, v}) => {
  const at = Math.max(4, wordAt(v, 'l12', d.cta.toLowerCase(), 0.6) - 4);
  const n = Math.max(0, Math.min(d.cta.length, Math.floor((f - at) / 2)));
  const sent = at + d.cta.length * 2 + 10;
  return (
    <AbsoluteFill>
      <Clip d={d} shot="morning" f={d.frames.morning - 1} len={d.frames.morning} zoom={[1.15, 1.25]} filter="blur(22px) brightness(.5) saturate(1.25)" />
      <Big f={f} size={150} top={480} from={1.4}>Comment</Big>
      <div style={{position: 'absolute', left: 60, right: 60, top: 680, height: 300, borderRadius: 150, background: '#fff', display: 'flex', alignItems: 'center', padding: '0 34px 0 70px', boxShadow: `0 0 0 ${10 + 6 * Math.sin(f / 5)}px rgba(61,245,160,.35), 0 50px 120px rgba(0,0,0,.6)`, transform: `scale(${0.7 + 0.3 * sp(f - 2, 11)})`}}>
        <div style={{flex: 1, fontFamily: F, fontWeight: 800, fontSize: d.cta.length > 5 ? 170 : 196, letterSpacing: '-.04em', color: '#0b0d12', whiteSpace: 'nowrap'}}>{d.cta.slice(0, n)}{f % 16 < 9 && <span style={{color: '#07925A', fontWeight: 600}}>|</span>}</div>
        <div style={{width: 212, height: 212, borderRadius: 212, background: '#07925A', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${f >= sent && f < sent + 5 ? 0.82 : 1})`}}><svg width="104" height="104" viewBox="0 0 24 24"><path d="M12 20V5M5 12l7-7 7 7" stroke="#fff" strokeWidth="3.4" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></div>
      </div>
    </AbsoluteFill>
  );
};

const nrm = (x: string) => x.toLowerCase().replace(/[^a-z0-9]/g, '');
// ------------------------------------------------------------------ captions: 1-3 words, the spoken one lights up
const Captions: React.FC<{f: number; v: NVoice; at: ReturnType<typeof timeline>['at']; text: Record<string, string>; hl: Set<string>}> = ({f, v, at, text, hl}) => {
  const k = Object.keys(at).find((x) => f >= at[x].vo - 1 && f < at[x].end);
  if (!k || !v[k]) return null;
  const words = align(text[k], v[k].words);
  const groups: NWord[][] = [];
  let cur: NWord[] = [];
  words.forEach((w) => {
    cur.push(w);
    if (cur.length >= 3 || cur.map((x) => x.w).join(' ').length > 14 || /[.,!?]$/.test(w.w)) { groups.push(cur); cur = []; }
  });
  if (cur.length) groups.push(cur);
  const t = (f - at[k].vo) / FPS;
  let gi = 0;
  groups.forEach((g, i) => { if (t >= g[0].s - 0.05) gi = i; });
  const g = groups[gi];
  if (t > g[g.length - 1].e + 0.35 && gi === groups.length - 1) return null;
  const win = !['l1', 'l2', 'l3', 'l4', 'l11'].includes(k);
  const s = sp(Math.round((t - g[0].s + 0.05) * FPS), 15, 0.35);
  if (k === 'l8' && nrm(g[0].w) === 'paid') return null; // the stamp says it
  const long = g.map((x) => x.w).join(' ').length;
  return (
    <div style={{position: 'absolute', left: 50, right: 50, top: 1400, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0 26px', fontFamily: F, fontWeight: 800, fontSize: long > 15 ? 92 : 112, lineHeight: 1.05, letterSpacing: '-.045em', transform: `translateY(${(1 - s) * 26}px) scale(${0.92 + 0.08 * s})`}}>
      {g.map((w, i) => {
        const said = t >= w.s - 0.04;
        const key = hl.has(w.w.toLowerCase().replace(/[^a-z0-9-]/g, ''));
        return <span key={i} style={{color: key && said ? (win ? MINT : RED) : '#fff', opacity: said ? 1 : 0.38, WebkitTextStroke: '14px rgba(4,5,12,.88)', paintOrder: 'stroke fill'}}>{w.w.replace(/[.,!]$/, '')}</span>;
      })}
    </div>
  );
};
/** show the script's spelling, on the transcriber's clock */
const align = (script: string, ws: NWord[]): NWord[] => {
  const sw = script.split(' ');
  const total = sw.reduce((a, w) => a + w.length, 0);
  const norm = (x: string) => x.toLowerCase().replace(/[^a-z0-9]/g, '');
  const st = ws[0].s, en = ws[ws.length - 1].e;
  // anchors: script words that whisper also wrote, in order
  const anchors: [number, number, number][] = [];
  let j = 0;
  sw.forEach((w, i) => { for (let q = j; q < Math.min(ws.length, j + 5); q++) if (norm(ws[q].w) === norm(w)) { anchors.push([i, ws[q].s, ws[q].e]); j = q + 1; break; } });
  const cum = sw.map((_, i) => sw.slice(0, i).reduce((a, w) => a + w.length, 0));
  return sw.map((w, i) => {
    const a = anchors.find((x) => x[0] === i);
    if (a) return {w, s: a[1], e: a[2]};
    const p = [...anchors].reverse().find((x) => x[0] < i), n = anchors.find((x) => x[0] > i);
    const c0 = p ? cum[p[0]] + sw[p[0]].length : 0, c1 = n ? cum[n[0]] : total, t0 = p ? p[2] : st, t1 = n ? n[1] : en;
    const q = (c: number) => t0 + ((c - c0) / Math.max(1, c1 - c0)) * (t1 - t0);
    return {w, s: q(cum[i]), e: q(cum[i] + w.length)};
  });
};

// ------------------------------------------------------------------ the film
export const Night: React.FC<{d: NData; v: NVoice; text: Record<string, string>}> = ({d, v, text}) => {
  const f = useCurrentFrame();
  const {at, total} = timeline(v);
  const seg = (k: string, C: React.FC<S>) => { const a = at[k]; const len = a.end - a.from; return f >= a.from && f < a.end ? <C f={f - a.from} len={len} d={d} v={v} /> : null; };
  const clip = (shot: string, zoom: [number, number]): React.FC<S> => (p) => <Clip d={d} shot={shot} f={p.f} len={p.len} zoom={zoom} />;
  const w = (k: string, p: string, def: number) => at[k].vo + wordAt(v, k, p, def);
  const fx = (n: string) => staticFile(`assets/audio/night/fx/${n}.mp3`);
  const hit = at.l1.from + wordAt(v, 'l1', 'four', 2.6) + 4;
  const cut6 = at.l6.from + Math.max(28, wordAt(v, 'l6', 'whatsapp', 2.2) - 3);
  const rwEnd = at.l5.from + Math.max(24, at.l5.end - at.l5.from - 16);
  const cues: [string, number, number][] = [
    ['buzz', 4, 0.75], ['ding', 3, 0.4], ['impact', hit, 0.95], ['pop', hit + 7, 0.4],
    ['whoosh', at.l3.from - 3, 0.35], ['ding', at.l4.from + 1, 0.35], ['impact', at.l4.from + 14, 0.95],
    ['rewind', at.l5.from, 0.8], ['impact', rwEnd, 0.5], ['ding', cut6 - 10, 0.35], ['pop', cut6, 0.45], ['pop', cut6 + 9, 0.6],
    ['whoosh', at.l7.from - 2, 0.4], ['pop', w('l7', d.hl[1], 1.6) - 3, 0.5], ['tick', w('l7', d.hl[3], 3.1), 0.8],
    ['pop', at.l8.from, 0.5], ['whoosh', w('l8', 'five', 1.7) - 5, 0.4], ['impact', w('l8', 'paid', 3.4), 0.6], ['cash', w('l8', 'paid', 3.4) + 2, 0.75],
    ['whoosh', at.l10.from - 3, 0.35], ['pop', at.l10.from + 16, 0.5], ['riser', Math.max(0, at.l12.from - 45), 0.45], ['impact', at.l12.from, 0.6],
    ...Array.from({length: 9}, (_, i): [string, number, number] => ['pop', at.l11.from + Math.round(i * 4.4), 0.28]),
    ...d.cta.split('').map((_, i): [string, number, number] => ['tick', w('l12', d.cta.toLowerCase(), 0.6) - 4 + i * 2, 0.45]),
  ];
  const hl = new Set(['four', 'thousand', 'five', 'hundred', 'shillings', 'asleep', 'answered', 'lost', 'again', 'whatsapp', 'seconds', 'styles', 'price', 'saturday', 'm-pesa', 'paid', 'booked', 'miss', 'clients', 'missed', d.cta.toLowerCase()]);
  const win = f >= at.l6.from && !(f >= at.l11.from && f < at.l12.from);
  // the night bed dies under the loss, the beat drops when the phone answers
  const nightVol = (x: number) => (x < rwEnd ? (x > at.l5.from ? 0 : 0.42) : 0);
  const winVol = (x: number) => { const g = x + cut6; return g >= at.l9.from && g < at.l10.from ? 0.10 : g >= at.l11.from && g < at.l12.from ? 0.04 : 0.24 * (g > total - 20 ? (total - g) / 20 : 1); };
  return (
    <AbsoluteFill style={{background: INK}}>
      {seg('l1', S1)}{seg('l2', clip('asleep', [1, 1.05]))}{seg('l3', clip('street', [1, 1.04]))}{seg('l4', S4)}{seg('l5', S5)}{seg('l6', S6)}{seg('l7', S7)}{seg('l8', S8)}{seg('l9', clip('asleep2', [1, 1.08]))}{seg('l10', S10)}{seg('l11', S11)}{seg('l12', S12)}
      <Grade f={f} win={win} />
      <Captions f={f} v={v} at={at} text={text} hl={hl} />
      {f === hit || f === at.l12.from ? <AbsoluteFill style={{background: 'rgba(255,255,255,.75)'}} /> : null}
      {Object.keys(at).map((k) => <Sequence key={k} from={at[k].vo} layout="none"><Html5Audio src={staticFile(`assets/audio/night/${d.id}/${k}.mp3`)} volume={1} /></Sequence>)}
      <Html5Audio src={fx('night')} volume={nightVol} />
      <Sequence from={cut6} layout="none"><Html5Audio src={fx('win')} loop volume={winVol} /></Sequence>
      {cues.map(([n, a, vol], i) => <Sequence key={i} from={Math.max(0, a)} durationInFrames={90} layout="none"><Html5Audio src={fx(n)} volume={vol} /></Sequence>)}
    </AbsoluteFill>
  );
};

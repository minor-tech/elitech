// 3-second style test: the clean "phone + numbered steps" explainer look (white grid, lime highlights,
// floating benefit stickers, boxed 2-3 word captions). Hook -> STEP 1 in 90 frames.
import React from 'react';
import {AbsoluteFill, Html5Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {FPS, HEIGHT, WIDTH, clamp} from '../theme';

const FONT = 'Poppins';
for (const w of ['500', '600', '700', '800']) loadFont({family: FONT, url: staticFile(`fonts/poppins-latin-${w}-normal.woff2`), weight: w});

export const STEPDEMO_FRAMES = 90;
const INK = '#0E1210';
const LIME = '#D4F75A';
const LIME_DEEP = '#B9E83A';
const WA = '#008069';
const sp = (f: number, at: number, damping = 12, mass = 0.6) => spring({frame: f - at, fps: FPS, config: {damping, mass, stiffness: 170}});
const fadeOut = (f: number, a: number, b: number) => interpolate(f, [a, b], [1, 0], clamp);

// ---------------------------------------------------------------- background: off-white grid + soft lime glows
const Background: React.FC = () => (
  <AbsoluteFill
    style={{
      backgroundColor: '#FBFCF8',
      backgroundImage: [
        'radial-gradient(520px 520px at 8% 4%, rgba(212,247,90,0.55), rgba(212,247,90,0) 70%)',
        'radial-gradient(640px 520px at 96% 98%, rgba(212,247,90,0.45), rgba(212,247,90,0) 70%)',
        'linear-gradient(#E8ECE3 2px, transparent 2px)',
        'linear-gradient(90deg, #E8ECE3 2px, transparent 2px)',
      ].join(','),
      backgroundSize: '100% 100%, 100% 100%, 54px 54px, 54px 54px',
    }}
  />
);

// ---------------------------------------------------------------- headline with highlighter words
type Word = {t: string; hl?: boolean};
const Headline: React.FC<{f: number; at: number; words: Word[]; size: number; step?: string; out?: [number, number]}> = ({f, at, words, size, step, out}) => {
  const o = out ? fadeOut(f, out[0], out[1]) : 1;
  const dy = out ? interpolate(f, [out[0], out[1]], [0, -40], clamp) : 0;
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: step ? 150 : 170, textAlign: 'center', opacity: o, transform: `translateY(${dy}px)`}}>
      {step && (
        <div style={{display: 'inline-block', transform: `scale(${sp(f, at)})`, background: INK, color: '#fff', fontFamily: FONT, fontWeight: 700, fontSize: 30, letterSpacing: 2, padding: '8px 22px', borderRadius: 40, marginBottom: 18}}>
          {step}
        </div>
      )}
      <div style={{fontFamily: FONT, fontWeight: 700, fontSize: size, lineHeight: 1.12, color: INK, letterSpacing: -1.5}}>
        {words.map((w, i) => {
          const s = sp(f, at + i * 3);
          return (
            <span key={i} style={{display: 'inline-block', marginRight: '0.24em', opacity: Math.min(1, s * 1.4), transform: `translateY(${(1 - s) * 26}px)`, position: 'relative'}}>
              {w.hl && (
                <span style={{position: 'absolute', left: -6, right: -6, bottom: '0.06em', height: '0.42em', background: LIME, borderRadius: 8, transformOrigin: 'left', transform: `scaleX(${sp(f, at + i * 3 + 6, 16)})`, zIndex: 0}} />
              )}
              <span style={{position: 'relative'}}>{w.t}</span>
            </span>
          );
        })}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- icons (simple, original line art)
const Tooth: React.FC<{c?: string}> = ({c = INK}) => (
  <svg width="64" height="64" viewBox="0 0 64 64" fill="none" stroke={c} strokeWidth="4.5" strokeLinejoin="round" strokeLinecap="round">
    <path d="M20 8c-8 0-12 7-11 15 1 7 4 11 5 18 1 8 2 15 6 15 4 0 4-12 12-12s8 12 12 12c4 0 5-7 6-15 1-7 4-11 5-18 1-8-3-15-11-15-6 0-8 3-12 3s-6-3-12-3z" />
  </svg>
);
const Bottle: React.FC = () => (
  <svg width="64" height="64" viewBox="0 0 64 64" fill="none" strokeWidth="4.5" strokeLinejoin="round" strokeLinecap="round">
    <rect x="22" y="4" width="20" height="10" rx="3" fill="#7DB7FF" stroke={INK} />
    <path d="M18 22c0-5 4-8 8-8h12c4 0 8 3 8 8v32c0 3-2 6-6 6H24c-4 0-6-3-6-6z" fill="#FFE27A" stroke={INK} />
    <path d="M24 34h16" stroke={INK} />
  </svg>
);
const Arm: React.FC = () => (
  <svg width="64" height="64" viewBox="0 0 64 64" fill="none" strokeWidth="4.5" strokeLinejoin="round" strokeLinecap="round">
    <path d="M10 52c4-14 10-22 16-28l-4-10c-1-3 1-6 4-6 2 0 4 1 5 3l6 12c8-2 16 2 18 10 2 9-4 17-14 19-10 2-22 1-31 0z" fill="#FFC24A" stroke={INK} />
    <path d="M36 40c3 2 7 2 10-1" stroke={INK} />
  </svg>
);
const Bolt: React.FC = () => (
  <svg width="56" height="56" viewBox="0 0 64 64" fill="none" stroke={INK} strokeWidth="4.5" strokeLinejoin="round">
    <path d="M36 4 12 36h16l-4 24 24-34H32z" fill="#FFF" />
  </svg>
);
const Ache: React.FC = () => (
  <svg width="64" height="64" viewBox="0 0 64 64" fill="none" strokeLinecap="round">
    <g transform="translate(6 10) scale(0.8)">
      <path d="M20 8c-8 0-12 7-11 15 1 7 4 11 5 18 1 8 2 15 6 15 4 0 4-12 12-12s8 12 12 12c4 0 5-7 6-15 1-7 4-11 5-18 1-8-3-15-11-15-6 0-8 3-12 3s-6-3-12-3z" stroke={INK} strokeWidth="5" strokeLinejoin="round" fill="#fff" />
    </g>
    <path d="M50 8l4-4M54 16h6M48 2v-0" stroke="#FF4D4D" strokeWidth="4.5" />
  </svg>
);

// ---------------------------------------------------------------- floating sticker card
const Sticker: React.FC<{f: number; at: number; x: number; y: number; rot: number; label: string; icon: React.ReactNode; lime?: boolean; until?: number; w?: number}> = ({f, at, x, y, rot, label, icon, lime, until, w = 168}) => {
  if (f < at) return null;
  const s = sp(f, at, 9, 0.7) * (until ? fadeOut(f, until, until + 6) : 1);
  const bob = Math.sin((f + at * 7) / 11) * 6;
  return (
    <div style={{position: 'absolute', left: x - w / 2, top: y - 84 + bob, width: w, transform: `scale(${s}) rotate(${rot}deg)`, background: lime ? LIME : '#fff', borderRadius: 30, padding: '18px 10px 14px', boxShadow: '0 18px 40px rgba(20,40,10,0.16), 0 2px 0 rgba(0,0,0,0.04)', textAlign: 'center', border: lime ? `3px solid ${LIME_DEEP}` : '3px solid #F0F2EC'}}>
      <div style={{display: 'flex', justifyContent: 'center'}}>{icon}</div>
      <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 24, color: INK, marginTop: 6, lineHeight: 1.15}}>{label}</div>
    </div>
  );
};

// ---------------------------------------------------------------- the phone + WhatsApp-style chat
const Bubble: React.FC<{f: number; at: number; me?: boolean; children: React.ReactNode}> = ({f, at, me, children}) => {
  if (f < at) return null;
  const s = sp(f, at, 12, 0.5);
  return (
    <div style={{alignSelf: me ? 'flex-end' : 'flex-start', maxWidth: '82%', transform: `scale(${s})`, transformOrigin: me ? 'right bottom' : 'left bottom', opacity: Math.min(1, s * 2), background: me ? '#D9FDD3' : '#fff', borderRadius: 18, padding: '12px 16px 10px', boxShadow: '0 1px 1px rgba(0,0,0,0.12)', fontFamily: FONT, fontWeight: 500, fontSize: 25, color: '#111B21', marginBottom: 10}}>
      {children}
    </div>
  );
};
const ChatButton: React.FC<{f: number; at: number; label: string; hl?: boolean}> = ({f, at, label, hl}) => {
  if (f < at) return null;
  const s = sp(f, at, 13, 0.5);
  return (
    <div style={{opacity: Math.min(1, s * 2), transform: `translateY(${(1 - s) * 18}px)`, background: hl ? '#E9FFD9' : '#fff', border: hl ? `3px solid ${LIME_DEEP}` : '3px solid transparent', borderRadius: 14, padding: '12px 0', textAlign: 'center', fontFamily: FONT, fontWeight: 600, fontSize: 23, color: WA, boxShadow: '0 1px 1px rgba(0,0,0,0.12)', marginTop: 8}}>
      {label}
    </div>
  );
};
const Typing: React.FC<{f: number; from: number; to: number}> = ({f, from, to}) =>
  f < from || f >= to ? null : (
    <div style={{alignSelf: 'flex-start', background: '#fff', borderRadius: 18, padding: '14px 18px', display: 'flex', gap: 8, marginBottom: 10}}>
      {[0, 1, 2].map((i) => (
        <div key={i} style={{width: 12, height: 12, borderRadius: 6, background: '#8696A0', transform: `translateY(${Math.sin((f - from) / 2 - i) * 4}px)`}} />
      ))}
    </div>
  );

const Phone: React.FC<{f: number}> = ({f}) => {
  const enter = sp(f, 0, 14, 0.8);
  const bump = f >= 46 && f < 56 ? Math.sin(((f - 46) / 10) * Math.PI) * 0.025 : 0;
  const bob = Math.sin(f / 14) * 5;
  const W = 560;
  const H = 1130;
  return (
    <div style={{position: 'absolute', left: (WIDTH - W) / 2, top: 470 + (1 - enter) * 120 + bob, width: W, height: H, transform: `scale(${0.94 + 0.06 * enter + bump})`, opacity: Math.min(1, enter * 1.5)}}>
      <div style={{position: 'absolute', inset: 0, borderRadius: 86, background: '#17191A', boxShadow: '0 50px 90px rgba(25,40,10,0.28), 0 0 0 3px #2C2F31 inset'}} />
      <div style={{position: 'absolute', inset: 16, borderRadius: 70, overflow: 'hidden', background: '#EFEAE2', display: 'flex', flexDirection: 'column'}}>
        {/* status bar + header */}
        <div style={{background: WA, color: '#fff', padding: '18px 34px 0', fontFamily: FONT, fontWeight: 600, fontSize: 22, display: 'flex', justifyContent: 'space-between'}}>
          <span>9:41</span>
          <span style={{letterSpacing: 2}}>▮▮▮</span>
        </div>
        <div style={{position: 'absolute', left: '50%', top: 14, width: 150, height: 40, marginLeft: -75, borderRadius: 24, background: '#000'}} />
        <div style={{background: WA, padding: '26px 24px 20px', display: 'flex', alignItems: 'center', gap: 16}}>
          <div style={{fontSize: 34, color: '#fff', fontFamily: FONT}}>‹</div>
          <div style={{width: 64, height: 64, borderRadius: 32, background: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <div style={{transform: 'scale(0.62)'}}>
              <Tooth c={WA} />
            </div>
          </div>
          <div style={{fontFamily: FONT, color: '#fff'}}>
            <div style={{fontWeight: 700, fontSize: 27}}>Sunny Smile Clinic</div>
            <div style={{fontWeight: 500, fontSize: 19, opacity: 0.85}}>{f >= 56 && f < 64 ? 'typing…' : 'online'}</div>
          </div>
        </div>
        {/* chat */}
        <div style={{flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', padding: '0 22px 14px'}}>
          <div style={{alignSelf: 'center', background: '#FFF3C4', color: '#54656F', fontFamily: FONT, fontWeight: 500, fontSize: 18, padding: '8px 16px', borderRadius: 10, marginBottom: 'auto', marginTop: 22, textAlign: 'center'}}>
            Messages are answered instantly, day or night
          </div>
          <Bubble f={f} at={50} me>
            Hi <span style={{fontSize: 17, color: '#667781', marginLeft: 10}}>9:41 ✓✓</span>
          </Bubble>
          <Typing f={f} from={56} to={64} />
          <Bubble f={f} at={64}>
            <div>
              Welcome to <b style={{fontWeight: 700}}>Sunny Smile Clinic</b>
            </div>
            <div style={{color: '#3B4A54'}}>How can we help you today?</div>
          </Bubble>
          <div style={{alignSelf: 'stretch', width: '82%'}}>
            <ChatButton f={f} at={70} label="Book an appointment" hl={f >= 82} />
            <ChatButton f={f} at={73} label="Prices & timings" />
            <ChatButton f={f} at={76} label="Talk to reception" />
          </div>
        </div>
        {/* input bar */}
        <div style={{display: 'flex', alignItems: 'center', gap: 12, padding: '10px 18px 30px'}}>
          <div style={{flex: 1, background: '#fff', borderRadius: 30, padding: '14px 22px', fontFamily: FONT, fontWeight: 500, fontSize: 22, color: '#8696A0'}}>{f >= 40 && f < 50 ? 'Hi' : 'Message'}</div>
          <div style={{width: 58, height: 58, borderRadius: 29, background: WA}} />
        </div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- boxed caption (2-3 words, one highlighted)
const CAPS: {from: number; to: number; words: Word[]}[] = [
  {from: 0, to: 15, words: [{t: 'How'}, {t: 'clinics'}, {t: 'book', hl: true}]},
  {from: 15, to: 30, words: [{t: 'patients'}, {t: 'on'}, {t: 'WhatsApp', hl: true}]},
  {from: 30, to: 46, words: [{t: 'with'}, {t: 'an'}, {t: 'AI agent.', hl: true}]},
  {from: 46, to: 64, words: [{t: 'A'}, {t: 'patient'}, {t: 'says', hl: true}]},
  {from: 64, to: 90, words: [{t: 'one', hl: true}, {t: 'word.'}]},
];
const Caption: React.FC<{f: number}> = ({f}) => {
  const c = CAPS.find((x) => f >= x.from && f < x.to);
  if (!c) return null;
  const s = sp(f, c.from, 14, 0.4);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1690, display: 'flex', justifyContent: 'center'}}>
      <div style={{transform: `scale(${0.9 + 0.1 * s})`, background: '#fff', border: `4px solid ${INK}`, borderRadius: 20, padding: '10px 26px', fontFamily: FONT, fontWeight: 700, fontSize: 48, color: INK, boxShadow: `0 8px 0 ${INK}`}}>
        {c.words.map((w, i) => (
          <span key={i} style={{marginRight: i < c.words.length - 1 ? 14 : 0, background: w.hl ? LIME : 'transparent', padding: w.hl ? '0 8px' : 0, borderRadius: 8}}>
            {w.t}
          </span>
        ))}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- sound: a soft pop per sticker, whoosh on the step change, message sounds
const SFX: {file: string; at: number; vol: number}[] = [
  {file: 'tick', at: 10, vol: 0.35},
  {file: 'tick', at: 16, vol: 0.35},
  {file: 'tick', at: 22, vol: 0.35},
  {file: 'swish', at: 44, vol: 0.4},
  {file: 'bubble1', at: 50, vol: 0.55},
  {file: 'bubble2', at: 64, vol: 0.55},
  {file: 'tick', at: 66, vol: 0.35},
  {file: 'button', at: 82, vol: 0.4},
];

export const StepDemo: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Background />
      <Phone f={f} />
      {/* hook stickers: who it's for */}
      <Sticker f={f} at={10} x={150} y={720} rot={-8} label="Dental" icon={<Tooth />} until={44} />
      <Sticker f={f} at={16} x={935} y={690} rot={8} label="Skin" icon={<Bottle />} until={44} />
      <Sticker f={f} at={22} x={160} y={1080} rot={7} label="Physio" icon={<Arm />} until={44} />
      {/* step 1 stickers: the story + the benefit */}
      <Sticker f={f} at={48} x={150} y={760} rot={-7} label="Patient with a toothache" icon={<Ache />} w={190} />
      <Sticker f={f} at={66} x={935} y={1180} rot={7} label="Replies in seconds" icon={<Bolt />} lime w={190} />
      {f < 46 && <Headline f={f} at={0} size={70} words={[{t: 'How'}, {t: 'Clinics'}, {t: 'Book'}, {t: 'Patients'}, {t: 'on'}, {t: 'WhatsApp', hl: true}, {t: 'with'}, {t: 'an'}, {t: 'AI Agent', hl: true}]} out={[40, 46]} />}
      {f >= 46 && <Headline f={f} at={46} size={76} step="STEP 1" words={[{t: 'Patient'}, {t: 'says'}, {t: '“Hi”', hl: true}]} />}
      <Caption f={f} />
      {SFX.map((s, i) => (
        <Sequence key={i} from={s.at} durationInFrames={30} layout="none">
          <Html5Audio src={staticFile(`assets/audio/lib/${s.file}.mp3`)} volume={s.vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

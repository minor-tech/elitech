// Step-explainer engine: one phone, a WhatsApp-style conversation that builds step by step, numbered STEP
// headlines with lime highlights, floating benefit stickers, outside panels (calendar / hot lead), boxed
// 2-3 word captions synced to the narrator, and a "Comment KEYWORD" close. Data: src/steps/data/<id>.json
// (content) + <id>.voice.json (voice durations + word timings from scripts/steps_voices.py).
import React from 'react';
import {AbsoluteFill, Html5Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {FPS, WIDTH, clamp} from '../theme';
import {INK, Icon, ToothPath} from './icons';

const FONT = 'Poppins';
for (const w of ['500', '600', '700', '800']) loadFont({family: FONT, url: staticFile(`fonts/poppins-latin-${w}-normal.woff2`), weight: w});

const LIME = '#D4F75A';
const LIME_DEEP = '#B9E83A';
const WA = '#008069';
const MPESA = '#39B54A';

// ---------------------------------------------------------------- data types
type Item = {t: string; at: number; [k: string]: any};
type Line = {id: string; text: string; step?: number; cta?: boolean; headline?: string; hl: string[]; stickers?: [string, string, number][]; items: Item[]; panel?: Item};
export type VideoData = {id: string; business: string; avatar: string; cta: string; ctaTitle: string; kinds: [string, string][]; lines: Line[]};
type Words = {w: string; s: number; e: number}[];
export type VoiceData = Record<string, {dur: number; words: Words; cap?: Words}>;

// ---------------------------------------------------------------- timeline
const LEAD = 0.25; // seconds of picture before the first word
const GAP = 0.45; // breath between lines
const TAIL = 2.6; // CTA card holds after the last word
type TL = {line: Line; from: number; vo: number; end: number; next: number}; // frames
export const timeline = (data: VideoData, voice: VoiceData) => {
  const out: TL[] = [];
  let t = LEAD;
  data.lines.forEach((line) => {
    const dur = voice[line.id]?.dur ?? Math.max(1.6, line.text.split(' ').length / 2.8);
    const from = Math.round(t * FPS);
    out.push({line, from, vo: dur, end: Math.round((t + dur) * FPS), next: 0});
    t += dur + (line.cta ? TAIL : GAP + (line.id === 'hook' ? 0.15 : 0));
  });
  out.forEach((x, i) => (x.next = i + 1 < out.length ? out[i + 1].from : Math.round(t * FPS)));
  return {lines: out, total: Math.round(t * FPS)};
};
const abs = (l: TL, at: number) => Math.max(l.from, Math.min(l.next - 4, at >= 0 ? l.from + Math.round(at * FPS) : l.end + Math.round(at * FPS)));

// ---------------------------------------------------------------- helpers
const sp = (f: number, at: number, damping = 13, mass = 0.6) => spring({frame: f - at, fps: FPS, config: {damping, mass, stiffness: 170}});
const nrm = (s: string) => s.toLowerCase().replace(/[^a-z0-9-]/g, '');
const Rich: React.FC<{text: string}> = ({text}) => (
  <>
    {text.split('\n').map((ln, i) => (
      <div key={i}>
        {ln.split(/(\*\*[^*]+\*\*)/).map((p, j) => (p.startsWith('**') ? <b key={j} style={{fontWeight: 700}}>{p.slice(2, -2)}</b> : <span key={j}>{p}</span>))}
      </div>
    ))}
  </>
);

// ---------------------------------------------------------------- background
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

// ---------------------------------------------------------------- headline
const Headline: React.FC<{f: number; at: number; text: string; size: number; step?: number; until: number}> = ({f, at, text, size, step, until}) => {
  if (f < at || f >= until) return null;
  const words = text.split(/(\*[^*]+\*)/).flatMap((chunk) => {
    const hl = chunk.startsWith('*') && chunk.endsWith('*');
    return chunk.replace(/\*/g, '').split(' ').filter(Boolean).map((t) => ({t, hl}));
  }).reduce<{t: string; hl: boolean}[]>((acc, w) => {
    // punctuation right after a highlighted chunk ("*Hot lead*? Flagged") sticks to the previous word
    if (/^[?!.,:;]+$/.test(w.t) && acc.length) acc[acc.length - 1] = {...acc[acc.length - 1], t: acc[acc.length - 1].t + w.t};
    else acc.push(w);
    return acc;
  }, []);
  const o = interpolate(f, [until - 5, until], [1, 0], clamp);
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: step ? 140 : 160, textAlign: 'center', opacity: o}}>
      {step !== undefined && (
        <div style={{display: 'inline-block', transform: `scale(${sp(f, at)})`, background: INK, color: '#fff', fontFamily: FONT, fontWeight: 700, fontSize: 30, letterSpacing: 2, padding: '8px 22px', borderRadius: 40, marginBottom: 16}}>
          STEP {step}
        </div>
      )}
      <div style={{fontFamily: FONT, fontWeight: 700, fontSize: size, lineHeight: 1.12, color: INK, letterSpacing: -1.5}}>
        {words.map((w, i) => {
          const s = sp(f, at + 2 + i * 2);
          return (
            <span key={i} style={{display: 'inline-block', marginRight: '0.24em', opacity: Math.min(1, s * 1.4), transform: `translateY(${(1 - s) * 24}px)`, position: 'relative'}}>
              {w.hl && <span style={{position: 'absolute', left: -6, right: -6, bottom: '0.06em', height: '0.42em', background: LIME, borderRadius: 8, transformOrigin: 'left', transform: `scaleX(${sp(f, at + 8 + i * 2, 16)})`}} />}
              <span style={{position: 'relative'}}>{w.t}</span>
            </span>
          );
        })}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- stickers
const Sticker: React.FC<{f: number; at: number; until: number; x: number; y: number; rot: number; label: string; icon: string; lime?: boolean}> = ({f, at, until, x, y, rot, label, icon, lime}) => {
  if (f < at || f >= until) return null;
  const s = sp(f, at, 9, 0.7) * interpolate(f, [until - 6, until], [1, 0], clamp);
  const bob = Math.sin((f + at * 7) / 11) * 6;
  const w = 196;
  return (
    <div style={{position: 'absolute', left: x - w / 2, top: y - 90 + bob, width: w, transform: `scale(${s}) rotate(${rot}deg)`, background: lime ? LIME : '#fff', borderRadius: 30, padding: '18px 12px 16px', boxShadow: '0 18px 40px rgba(20,40,10,0.16)', textAlign: 'center', border: lime ? `3px solid ${LIME_DEEP}` : '3px solid #F0F2EC'}}>
      <div style={{display: 'flex', justifyContent: 'center'}}>
        <Icon name={icon} size={60} />
      </div>
      <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 24, color: INK, marginTop: 6, lineHeight: 1.15}}>{label}</div>
    </div>
  );
};

// ---------------------------------------------------------------- illustrations for media cards
const Illustration: React.FC<{kind: string}> = ({kind}) => {
  const box = {width: '100%', height: 230, borderRadius: 14, overflow: 'hidden' as const, marginBottom: 8};
  if (kind === 'house' || kind === 'house2') {
    const big = kind === 'house2';
    return (
      <div style={{...box, background: 'linear-gradient(#9FD3FF, #DDF1FF)'}}>
        <svg width="100%" height="230" viewBox="0 0 400 230">
          <rect x="0" y="170" width="400" height="60" fill={big ? '#7BC96F' : '#9BD58F'} />
          {big && <circle cx="340" cy="150" r="34" fill="#4FA34A" />}
          <rect x="80" y="90" width="210" height="100" fill="#FFF4E0" stroke={INK} strokeWidth="4" />
          <path d="M60 96 185 30l125 66" fill="#E76F51" stroke={INK} strokeWidth="4" />
          <rect x="165" y="130" width="40" height="60" fill="#8D5B3E" stroke={INK} strokeWidth="4" />
          <rect x="100" y="115" width="44" height="36" fill="#9FD3FF" stroke={INK} strokeWidth="4" />
          <rect x="226" y="115" width="44" height="36" fill="#9FD3FF" stroke={INK} strokeWidth="4" />
          {!big && (
            <g>
              <circle cx="360" cy="40" r="22" fill="rgba(0,0,0,0.55)" />
              <path d="M353 29l18 11-18 11z" fill="#fff" />
            </g>
          )}
        </svg>
      </div>
    );
  }
  if (kind === 'bag')
    return (
      <div style={{...box, background: 'linear-gradient(#F3EDE6, #E6DCD0)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <svg width="220" height="200" viewBox="0 0 220 200">
          <path d="M70 70V52a40 40 0 0 1 80 0v18" fill="none" stroke="#3B2A20" strokeWidth="10" />
          <path d="M30 70h160l-14 120H44z" fill="#2B2B2B" stroke={INK} strokeWidth="4" />
          <g fill="#C9A86A" opacity="0.85">
            {[0, 1, 2, 3].map((r) => [0, 1, 2, 3].map((c) => <circle key={`${r}${c}`} cx={62 + c * 32 + (r % 2) * 16} cy={98 + r * 24} r="5" />))}
          </g>
          <rect x="92" y="84" width="36" height="14" rx="4" fill="#C9A86A" />
        </svg>
      </div>
    );
  if (kind === 'cert')
    return (
      <div style={{...box, background: '#EEE9E1', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 12}}>
        <div style={{width: 170, height: 120, background: '#fff', borderRadius: 10, border: `3px solid ${INK}`, padding: 12, fontFamily: FONT, fontSize: 16, fontWeight: 700, color: INK}}>
          CERTIFICATE OF AUTHENTICITY
          <div style={{height: 6, background: '#E4DED4', marginTop: 10, borderRadius: 3}} />
          <div style={{height: 6, background: '#E4DED4', marginTop: 8, width: '70%', borderRadius: 3}} />
          <div style={{marginTop: 10, color: '#1FA855'}}>✔ Verified</div>
        </div>
        <div style={{width: 110, height: 120, borderRadius: 10, background: 'radial-gradient(circle at 40% 40%, #5A4636, #2B2B2B)', border: `3px solid ${INK}`}} />
      </div>
    );
  if (kind === 'shoe')
    return (
      <div style={{...box, background: 'linear-gradient(#FFE9F0, #FFD3E2)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <svg width="260" height="170" viewBox="0 0 260 170">
          <path d="M20 120V60h56c8 30 40 38 72 46l64 16c16 4 24 16 24 30v8H20z" fill="#111" stroke={INK} strokeWidth="4" />
          <path d="M20 140h236" stroke="#E63B6F" strokeWidth="10" />
          <path d="M200 150l20 20" stroke="#E63B6F" strokeWidth="8" />
        </svg>
      </div>
    );
  return <div style={{...box, background: '#ddd'}} />;
};

// ---------------------------------------------------------------- chat pieces
const bubbleBase = (me: boolean): React.CSSProperties => ({alignSelf: me ? 'flex-end' : 'flex-start', maxWidth: '84%', background: me ? '#D9FDD3' : '#fff', borderRadius: 18, padding: '12px 16px 10px', boxShadow: '0 1px 1px rgba(0,0,0,0.12)', fontFamily: FONT, fontWeight: 500, fontSize: 24, lineHeight: 1.3, color: '#111B21', marginBottom: 10});
const Pop: React.FC<{f: number; at: number; me?: boolean; children: React.ReactNode; style?: React.CSSProperties}> = ({f, at, me, children, style}) => {
  const s = sp(f, at, 12, 0.5);
  return <div style={{transform: `scale(${s})`, transformOrigin: me ? 'right bottom' : 'left bottom', opacity: Math.min(1, s * 2), ...style}}>{children}</div>;
};
const Btns: React.FC<{f: number; it: Item}> = ({f, it}) => (
  <div style={{alignSelf: 'flex-start', width: '84%', marginTop: -4, marginBottom: 10}}>
    {(it.labels as string[]).map((label, i) => {
      const at = it._at + i * 3;
      if (f < at) return null;
      const s = sp(f, at, 13, 0.5);
      const picked = it.pick === i && it._pickAt !== undefined && f >= it._pickAt;
      const dim = (it.dim ?? []).includes(i);
      return (
        <div key={i} style={{opacity: Math.min(1, s * 2) * (dim ? 0.45 : 1), transform: `translateY(${(1 - s) * 16}px) scale(${picked ? 1 + 0.04 * Math.max(0, 1 - (f - it._pickAt) / 6) : 1})`, background: picked ? '#E9FFD9' : '#fff', border: picked ? `3px solid ${LIME_DEEP}` : '3px solid transparent', borderRadius: 14, padding: '11px 0', textAlign: 'center', fontFamily: FONT, fontWeight: 600, fontSize: 22, color: dim ? '#8696A0' : WA, boxShadow: '0 1px 1px rgba(0,0,0,0.12)', marginTop: 7, textDecoration: dim ? 'line-through' : 'none'}}>
          {label}
        </div>
      );
    })}
  </div>
);
const MpesaCard: React.FC<{f: number; it: Item; business: string}> = ({f, it, business}) => {
  const paid = f >= it._paidAt;
  return (
    <div style={{...bubbleBase(false), width: '84%', padding: 0, overflow: 'hidden'}}>
      <div style={{background: MPESA, color: '#fff', padding: '12px 16px', fontWeight: 800, fontSize: 26, letterSpacing: 1}}>M-PESA</div>
      <div style={{padding: '12px 16px'}}>
        <div style={{fontWeight: 600}}>{it.label ?? 'Deposit'} · {it.amount}</div>
        <div style={{color: '#54656F', fontSize: 20}}>Pay to {business} · Till</div>
        {!paid ? (
          <div style={{marginTop: 10, background: MPESA, color: '#fff', textAlign: 'center', borderRadius: 12, padding: '10px 0', fontWeight: 700, transform: `scale(${f >= it._paidAt - 8 ? 0.96 : 1})`}}>Pay with M-Pesa</div>
        ) : (
          <div style={{marginTop: 10, background: '#E9FBEA', color: '#1C7C2B', borderRadius: 12, padding: '10px 12px', fontWeight: 700, transform: `scale(${sp(f, it._paidAt, 10)})`}}>✓ {it.amount} received</div>
        )}
      </div>
    </div>
  );
};
const Track: React.FC<{f: number; it: Item}> = ({f, it}) => (
  <div style={{...bubbleBase(false), width: '84%'}}>
    <div style={{fontWeight: 700, marginBottom: 6}}>Order #LC-2041</div>
    {(it.steps as string[]).map((s, i) => {
      const done = f >= it._doneAt[i];
      return (
        <div key={i} style={{display: 'flex', alignItems: 'center', gap: 12, marginTop: 8, color: done ? '#111B21' : '#9AA5AB'}}>
          <div style={{width: 30, height: 30, borderRadius: 15, background: done ? '#1FA855' : '#E3E8EA', color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 18, transform: `scale(${done ? sp(f, it._doneAt[i], 9) : 1})`}}>{done ? '✓' : ''}</div>
          {s}
        </div>
      );
    })}
  </div>
);
const Review: React.FC<{f: number; it: Item}> = ({f, it}) => (
  <div style={{...bubbleBase(false), width: '84%'}}>
    <div>How was your visit? Tap to rate:</div>
    <div style={{fontSize: 40, letterSpacing: 4, marginTop: 6}}>
      {[0, 1, 2, 3, 4].map((i) => (
        <span key={i} style={{color: f >= it._at + 14 + i * 3 ? '#FFC107' : '#D5DADD'}}>★</span>
      ))}
    </div>
    <div style={{marginTop: 6, background: '#F0F2F5', borderRadius: 10, padding: '8px 12px', color: WA, fontWeight: 600, fontSize: 21}}>Write a Google review</div>
  </div>
);
const Pin: React.FC<{it: Item}> = ({it}) => (
  <div style={{...bubbleBase(false), width: '84%', padding: 8}}>
    <div style={{height: 180, borderRadius: 12, background: '#E8F0E4', position: 'relative', overflow: 'hidden'}}>
      <svg width="100%" height="180" viewBox="0 0 400 180">
        <path d="M0 120 400 60M120 0l60 180M0 40l400 100" stroke="#fff" strokeWidth="14" />
        <path d="M260 0l-40 180" stroke="#FFE7A3" strokeWidth="12" />
      </svg>
      <div style={{position: 'absolute', left: '50%', top: 40, marginLeft: -26}}>
        <Icon name="pin" size={52} />
      </div>
    </div>
    <div style={{padding: '8px 8px 2px', fontWeight: 600, fontSize: 22}}>📍 {it.label}</div>
  </div>
);
const Handoff: React.FC<{f: number; it: Item}> = ({f, it}) => (
  <>
    <div style={{alignSelf: 'center', background: '#E1F2FB', color: '#54656F', fontFamily: FONT, fontWeight: 600, fontSize: 19, padding: '7px 16px', borderRadius: 10, marginBottom: 10}}>{it.name} joined the chat</div>
    {f >= it._at + 14 && (
      <Pop f={f} at={it._at + 14}>
        <div style={{...bubbleBase(false), maxWidth: '100%'}}>
          <div style={{color: '#E0457B', fontWeight: 700, fontSize: 20}}>{it.name}</div>
          Hi! I'm here, how can I help? 😊
        </div>
      </Pop>
    )}
  </>
);
const Typing: React.FC<{f: number; it: Item}> = ({f, it}) => (
  <div style={{alignSelf: 'flex-start', background: '#fff', borderRadius: 18, padding: '14px 18px', display: 'flex', gap: 8, marginBottom: 10}}>
    {[0, 1, 2].map((i) => (
      <div key={i} style={{width: 12, height: 12, borderRadius: 6, background: '#8696A0', transform: `translateY(${Math.sin((f - it._at) / 2 - i) * 4}px)`}} />
    ))}
  </div>
);

const ChatItem: React.FC<{f: number; it: Item; business: string}> = ({f, it, business}) => {
  switch (it.t) {
    case 'out':
    case 'in': {
      const me = it.t === 'out';
      return (
        <Pop f={f} at={it._at} me={me} style={{alignSelf: me ? 'flex-end' : 'flex-start', maxWidth: '84%'}}>
          <div style={{...bubbleBase(me), maxWidth: '100%'}}>
            {it.quote && <div style={{background: 'rgba(0,0,0,0.06)', borderLeft: `5px solid ${WA}`, borderRadius: 8, padding: '6px 10px', fontSize: 19, color: '#54656F', marginBottom: 6}}>📷 Ad · {it.quote}</div>}
            <Rich text={it.text} />
            {me && <span style={{fontSize: 16, color: '#53BDEB', marginLeft: 10}}>✓✓</span>}
          </div>
        </Pop>
      );
    }
    case 'outimg':
      return (
        <Pop f={f} at={it._at} me style={{alignSelf: 'flex-end', width: '62%'}}>
          <div style={{...bubbleBase(true), maxWidth: '100%', padding: 8}}>
            <Illustration kind={it.kind} />
            <div style={{padding: '0 6px 4px'}}>{it.text}</div>
          </div>
        </Pop>
      );
    case 'media':
      return (
        <Pop f={f} at={it._at} style={{alignSelf: 'flex-start', width: '84%'}}>
          <div style={{...bubbleBase(false), maxWidth: '100%', padding: 8}}>
            <Illustration kind={it.kind} />
            <div style={{padding: '0 6px 4px'}}>
              <Rich text={it.caption} />
            </div>
          </div>
        </Pop>
      );
    case 'typing':
      return f < it._until ? <Typing f={f} it={it} /> : null;
    case 'buttons':
      return <Btns f={f} it={it} />;
    case 'mpesa':
      return (
        <Pop f={f} at={it._at} style={{alignSelf: 'flex-start', width: '100%'}}>
          <MpesaCard f={f} it={it} business={business} />
        </Pop>
      );
    case 'track':
      return (
        <Pop f={f} at={it._at} style={{alignSelf: 'flex-start', width: '100%'}}>
          <Track f={f} it={it} />
        </Pop>
      );
    case 'review':
      return (
        <Pop f={f} at={it._at} style={{alignSelf: 'flex-start', width: '100%'}}>
          <Review f={f} it={it} />
        </Pop>
      );
    case 'pin':
      return (
        <Pop f={f} at={it._at} style={{alignSelf: 'flex-start', width: '100%'}}>
          <Pin it={it} />
        </Pop>
      );
    case 'handoff':
      return <Handoff f={f} it={it} />;
    default:
      return null;
  }
};

// sheets that cover the chat (WhatsApp-flow style): style list, stylist list, slot picker, form
const Sheet: React.FC<{f: number; it: Item; business: string}> = ({f, it, business}) => {
  const s = sp(f, it._at, 15, 0.6) * interpolate(f, [it._until - 6, it._until], [1, 0], clamp);
  const picked = it._pickAt !== undefined && f >= it._pickAt;
  let body: React.ReactNode = null;
  if (it.t === 'sheet')
    body = (it.rows as string[][]).map((r, i) => {
      const on = picked && it.pick === i;
      return (
        <div key={i} style={{display: 'flex', alignItems: 'center', gap: 14, padding: '14px 10px', borderBottom: '2px solid #F0F2F5', background: on ? '#EEFFE3' : 'transparent', borderRadius: 12, opacity: f >= it._at + 4 + i * 2 ? 1 : 0}}>
          {it.avatars && <div style={{width: 52, height: 52, borderRadius: 26, background: ['#FFC9A8', '#C9B8FF', '#A8E6CF'][i % 3], border: `3px solid ${INK}`}} />}
          <div style={{flex: 1}}>
            <div style={{fontWeight: 600, fontSize: 24}}>{r[0]}</div>
            <div style={{color: '#667781', fontSize: 19}}>{r[1]}</div>
          </div>
          {r[2] && <div style={{fontWeight: 600, fontSize: 21, color: '#111B21'}}>{r[2]}</div>}
          <div style={{width: 28, height: 28, borderRadius: 14, border: `3px solid ${on ? WA : '#C5CDD2'}`, background: on ? WA : 'transparent'}} />
        </div>
      );
    });
  if (it.t === 'slots')
    body = (
      <div>
        <div style={{display: 'flex', gap: 10, marginBottom: 18}}>
          {(it.days as string[]).map((d, i) => (
            <div key={i} style={{flex: 1, textAlign: 'center', padding: '12px 0', borderRadius: 14, fontWeight: 600, fontSize: 20, background: i === it.day ? WA : '#F0F2F5', color: i === it.day ? '#fff' : '#111B21'}}>{d}</div>
          ))}
        </div>
        <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12}}>
          {(it.times as string[]).map((tm, i) => {
            const taken = (it.taken ?? []).includes(i);
            const on = picked && it.pick === i;
            return (
              <div key={i} style={{textAlign: 'center', padding: '16px 0', borderRadius: 14, fontWeight: 600, fontSize: 22, border: `3px solid ${on ? LIME_DEEP : taken ? '#EEE' : '#D6EEDD'}`, background: on ? '#EEFFE3' : taken ? '#F6F6F6' : '#fff', color: taken ? '#B8C0C4' : WA, textDecoration: taken ? 'line-through' : 'none'}}>{tm}</div>
            );
          })}
        </div>
      </div>
    );
  if (it.t === 'form')
    body = (it.fields as string[][]).map((fl, i) => {
      const filled = f >= it._fillAt[i];
      const n = filled ? Math.min(fl[1].length, Math.floor((f - it._fillAt[i]) * 1.6)) : 0;
      return (
        <div key={i} style={{marginBottom: 16}}>
          <div style={{color: '#667781', fontSize: 19, marginBottom: 4}}>{fl[0]}</div>
          <div style={{border: `3px solid ${filled ? WA : '#D5DADD'}`, borderRadius: 12, padding: '12px 14px', fontSize: 23, fontWeight: 600, minHeight: 32}}>{fl[1].slice(0, n)}</div>
        </div>
      );
    });
  const title = it.title ?? (it.t === 'slots' ? 'Pick a time' : it.t === 'form' ? 'New patient form' : '');
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: '78%', background: '#fff', borderRadius: '30px 30px 0 0', boxShadow: '0 -10px 30px rgba(0,0,0,0.15)', transform: `translateY(${(1 - s) * 100}%)`, padding: '18px 24px', fontFamily: FONT, color: '#111B21'}}>
      <div style={{width: 60, height: 6, borderRadius: 3, background: '#D5DADD', margin: '0 auto 14px'}} />
      <div style={{fontSize: 18, color: '#667781', fontWeight: 600}}>{business}</div>
      <div style={{fontSize: 28, fontWeight: 700, marginBottom: 14}}>{title}</div>
      {body}
      {(it.t === 'form' || picked) && (
        <div style={{position: 'absolute', left: 24, right: 24, bottom: 26, background: WA, color: '#fff', textAlign: 'center', borderRadius: 30, padding: '14px 0', fontWeight: 700, fontSize: 24}}>{it.t === 'form' ? 'Submit' : 'Continue'}</div>
      )}
    </div>
  );
};

// ---------------------------------------------------------------- phone
const Phone: React.FC<{f: number; data: VideoData; chat: Item[]; sheets: Item[]; hidden: number}> = ({f, data, chat, sheets, hidden}) => {
  const enter = sp(f, 0, 14, 0.8);
  const leave = interpolate(f, [hidden, hidden + 10], [0, 1], clamp);
  const bob = Math.sin(f / 16) * 5;
  const W = 600;
  const H = 1190;
  const typing = chat.some((c) => c.t === 'typing' && f >= c._at && f < c._until);
  // the customer types an outgoing message into the box (~0.6 s) before it is sent
  const nextOut = chat.find((c) => (c.t === 'out' || c.t === 'outimg') && c._hideAt === undefined && f >= c._at - 18 && f < c._at);
  const draft = nextOut ? String(nextOut.text).split('\n')[0].slice(0, Math.max(1, Math.round(((f - (nextOut._at - 18)) / 14) * String(nextOut.text).length))) : '';
  return (
    <div style={{position: 'absolute', left: (WIDTH - W) / 2, top: 430 + (1 - enter) * 120 + bob + leave * 900, width: W, height: H, transform: `scale(${0.94 + 0.06 * enter})`, opacity: Math.min(1, enter * 1.5) * (1 - leave)}}>
      <div style={{position: 'absolute', inset: 0, borderRadius: 90, background: '#17191A', boxShadow: '0 50px 90px rgba(25,40,10,0.28), 0 0 0 3px #2C2F31 inset'}} />
      <div style={{position: 'absolute', inset: 16, borderRadius: 74, overflow: 'hidden', background: '#EFEAE2', display: 'flex', flexDirection: 'column'}}>
        <div style={{background: WA, color: '#fff', padding: '18px 36px 0', fontFamily: FONT, fontWeight: 600, fontSize: 22, display: 'flex', justifyContent: 'space-between'}}>
          <span>9:41</span>
          <span style={{letterSpacing: 2}}>▮▮▮</span>
        </div>
        <div style={{position: 'absolute', left: '50%', top: 14, width: 150, height: 40, marginLeft: -75, borderRadius: 24, background: '#000', zIndex: 3}} />
        <div style={{background: WA, padding: '24px 24px 18px', display: 'flex', alignItems: 'center', gap: 16}}>
          <div style={{fontSize: 34, color: '#fff', fontFamily: FONT}}>‹</div>
          <div style={{width: 64, height: 64, borderRadius: 32, background: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <Icon name={data.avatar} size={40} />
          </div>
          <div style={{fontFamily: FONT, color: '#fff'}}>
            <div style={{fontWeight: 700, fontSize: 27}}>{data.business}</div>
            <div style={{fontWeight: 500, fontSize: 19, opacity: 0.85}}>{typing ? 'typing…' : 'online'}</div>
          </div>
        </div>
        <div style={{flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', padding: '0 22px 12px', overflow: 'hidden', position: 'relative'}}>
          {chat.filter((c) => f >= c._at && (c._hideAt === undefined || f < c._hideAt)).map((c, i) => (
            <ChatItem key={i} f={f} it={c} business={data.business} />
          ))}
        </div>
        <div style={{display: 'flex', alignItems: 'center', gap: 12, padding: '10px 18px 30px'}}>
          <div style={{flex: 1, background: '#fff', borderRadius: 30, padding: '14px 22px', fontFamily: FONT, fontWeight: 500, fontSize: 22, color: draft ? '#111B21' : '#8696A0', whiteSpace: 'nowrap', overflow: 'hidden'}}>{draft || 'Message'}</div>
          <div style={{width: 58, height: 58, borderRadius: 29, background: WA}} />
        </div>
        {sheets.filter((s) => f >= s._at && f < s._until).map((s, i) => (
          <Sheet key={i} f={f} it={s} business={data.business} />
        ))}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- outside panels (front-desk calendar, hot lead)
const Panel: React.FC<{f: number; it: Item}> = ({f, it}) => {
  if (f < it._at || f >= it._until) return null;
  const s = sp(f, it._at, 12, 0.7) * interpolate(f, [it._until - 6, it._until], [1, 0], clamp);
  if (it.t === 'lead')
    return (
      <div style={{position: 'absolute', left: 140, right: 140, top: 760, transform: `scale(${s}) rotate(-2deg)`, background: '#fff', borderRadius: 30, border: `4px solid ${INK}`, padding: '26px 30px', boxShadow: `0 14px 0 ${INK}`, fontFamily: FONT}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
          <Icon name="fire" size={56} />
          <div style={{fontWeight: 800, fontSize: 40, color: INK}}>HOT LEAD</div>
        </div>
        <div style={{fontWeight: 600, fontSize: 30, marginTop: 10}}>{it.name}</div>
        <div style={{display: 'flex', gap: 10, marginTop: 14, flexWrap: 'wrap'}}>
          {(it.tags as string[]).map((t, i) => (
            <div key={i} style={{background: LIME, borderRadius: 20, padding: '8px 18px', fontWeight: 700, fontSize: 24, transform: `scale(${sp(f, it._at + 8 + i * 4)})`}}>{t}</div>
          ))}
        </div>
      </div>
    );
  // dashboard
  const isNew = f >= it._newAt;
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: 720, transform: `scale(${s})`, background: '#16191C', borderRadius: 30, padding: '24px 26px', boxShadow: '0 30px 60px rgba(0,0,0,0.3)', fontFamily: FONT, color: '#fff'}}>
      <div style={{fontWeight: 700, fontSize: 28, marginBottom: 14}}>📅 {it.title}</div>
      {(it.rows as any[][]).map((r, i) => {
        const urgent = r[3] && isNew;
        const show = i > 0 || isNew;
        return (
          <div key={i} style={{display: 'flex', alignItems: 'center', gap: 16, padding: '14px 16px', borderRadius: 16, marginBottom: 10, background: urgent ? '#fff' : '#23282D', color: urgent ? INK : '#fff', opacity: show ? 1 : 0, transform: `scale(${i === 0 && isNew ? sp(f, it._newAt, 10) : 1})`}}>
            <div style={{fontWeight: 700, fontSize: 26, width: 80}}>{r[0]}</div>
            <div style={{flex: 1}}>
              <div style={{fontWeight: 600, fontSize: 24}}>{r[1]}</div>
              {r[2] && <div style={{display: 'inline-block', marginTop: 6, background: '#E53935', color: '#fff', borderRadius: 8, padding: '3px 10px', fontWeight: 700, fontSize: 18}}>{r[2]}</div>}
            </div>
          </div>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- captions
type Cap = {text: string; from: number; to: number; hl: boolean[]};
const buildCaps = (tl: TL[], voice: VoiceData): Cap[] => {
  const caps: Cap[] = [];
  tl.forEach((l) => {
    const words = voice[l.line.id]?.cap ?? voice[l.line.id]?.words ?? [];
    const hl = new Set(l.line.hl.map(nrm));
    let cur: {w: string; s: number}[] = [];
    const flush = (endS: number) => {
      if (!cur.length) return;
      caps.push({text: cur.map((c) => c.w).join(' '), from: l.from + Math.round(cur[0].s * FPS), to: l.from + Math.round(endS * FPS), hl: cur.map((c) => hl.has(nrm(c.w)))});
      cur = [];
    };
    words.forEach((w, i) => {
      cur.push({w: w.w, s: w.s});
      const last = i === words.length - 1;
      if (cur.length >= 3 || /[.,!?:]$/.test(w.w) || last) flush(last ? w.e + 0.3 : words[i + 1].s);
    });
  });
  return caps;
};
const Caption: React.FC<{f: number; caps: Cap[]}> = ({f, caps}) => {
  const c = caps.find((x) => f >= x.from && f < x.to);
  if (!c) return null;
  const s = sp(f, c.from, 14, 0.4);
  const ws = c.text.split(' ');
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1700, display: 'flex', justifyContent: 'center'}}>
      <div style={{transform: `scale(${0.9 + 0.1 * s})`, background: '#fff', border: `4px solid ${INK}`, borderRadius: 20, padding: '10px 26px', fontFamily: FONT, fontWeight: 700, fontSize: 48, color: INK, boxShadow: `0 8px 0 ${INK}`, maxWidth: 940, textAlign: 'center'}}>
        {ws.map((w, i) => (
          <span key={i} style={{marginRight: i < ws.length - 1 ? 14 : 0, background: c.hl[i] ? LIME : 'transparent', padding: c.hl[i] ? '0 8px' : 0, borderRadius: 8}}>{w}</span>
        ))}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- CTA close
const Close: React.FC<{f: number; at: number; data: VideoData}> = ({f, at, data}) => {
  if (f < at) return null;
  const words = data.ctaTitle.split(/(\*[^*]+\*)/).filter(Boolean);
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 0, right: 0, top: 430, display: 'flex', justifyContent: 'center', gap: 40}}>
        {data.kinds.map(([label, icon], i) => (
          <div key={i} style={{transform: `scale(${sp(f, at + 4 + i * 4, 9)}) rotate(${[-6, 0, 6][i]}deg)`, background: '#fff', borderRadius: 30, padding: '18px 12px', width: 190, textAlign: 'center', boxShadow: '0 18px 40px rgba(20,40,10,0.16)', border: '3px solid #F0F2EC'}}>
            <div style={{display: 'flex', justifyContent: 'center'}}>
              <Icon name={icon} size={64} />
            </div>
            <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 26, marginTop: 6}}>{label}</div>
          </div>
        ))}
      </div>
      <div style={{position: 'absolute', left: 60, right: 60, top: 200, textAlign: 'center', fontFamily: FONT, fontWeight: 700, fontSize: 82, lineHeight: 1.1, color: INK, letterSpacing: -1.5, transform: `scale(${sp(f, at)})`}}>
        {words.map((w, i) =>
          w.startsWith('*') ? (
            <span key={i} style={{position: 'relative', display: 'inline-block'}}>
              <span style={{position: 'absolute', left: -6, right: -6, bottom: '0.08em', height: '0.42em', background: LIME, borderRadius: 8}} />
              <span style={{position: 'relative'}}>{w.slice(1, -1)}</span>
            </span>
          ) : (
            <span key={i}>{w}</span>
          ),
        )}
      </div>
      <div style={{position: 'absolute', left: 150, right: 150, top: 760, transform: `scale(${sp(f, at + 10, 10)})`, background: INK, borderRadius: 44, padding: '40px 30px 46px', textAlign: 'center', boxShadow: '0 30px 60px rgba(0,0,0,0.3)'}}>
        <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 40, color: '#fff', marginBottom: 20}}>Comment</div>
        <div style={{display: 'inline-flex', alignItems: 'center', gap: 20, background: LIME, borderRadius: 30, padding: '18px 44px', transform: `scale(${1 + 0.04 * Math.sin((f - at) / 5)})`}}>
          <div style={{width: 74, height: 74, borderRadius: 37, background: '#25D366', border: `5px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 40}}>💬</div>
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 96, color: INK, letterSpacing: 2}}>{data.cta}</div>
        </div>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1160, textAlign: 'center', fontFamily: FONT, fontWeight: 600, fontSize: 40, color: INK, opacity: interpolate(f, [at + 20, at + 30], [0, 1], clamp)}}>I'll set it up for you</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- build the per-frame plan once per video
const plan = (data: VideoData, voice: VoiceData) => {
  const {lines: tl, total} = timeline(data, voice);
  const chat: Item[] = [];
  const sheets: Item[] = [];
  const panels: Item[] = [];
  const sfx: {file: string; at: number; vol: number}[] = [];
  tl.forEach((l) => {
    if (l.line.step) sfx.push({file: 'swish', at: l.from - 3, vol: 0.18});
    const items: Item[] = l.line.items.map((it) => ({...it, _at: abs(l, it.at)}));
    items.forEach((it) => {
      if (it.until !== undefined) it._until = abs(l, it.until);
      if (it.pickAt !== undefined) it._pickAt = abs(l, it.pickAt);
      if (it.paidAt !== undefined) it._paidAt = abs(l, it.paidAt);
      if (it.doneAt) it._doneAt = (it.doneAt as number[]).map((d) => abs(l, d));
      if (it.fillAt) it._fillAt = (it.fillAt as number[]).map((d) => abs(l, d));
      if (['sheet', 'slots', 'form'].includes(it.t)) {
        it._until = l.next;
        sheets.push(it);
        sfx.push({file: 'tick', at: it._at, vol: 0.3});
        if (it._pickAt) sfx.push({file: 'button', at: it._pickAt, vol: 0.35});
      } else if (it.t === 'pickbtn') {
        const prev = [...chat].reverse().find((c) => c.t === 'buttons');
        if (prev) {
          prev.pick = 0;
          prev._pickAt = it._at;
          sfx.push({file: 'button', at: it._at, vol: 0.35});
        }
      } else {
        chat.push(it);
        if (it.t === 'out' || it.t === 'outimg') sfx.push({file: 'bubble1', at: it._at, vol: 0.45});
        if (['in', 'media', 'mpesa', 'track', 'review', 'pin'].includes(it.t)) sfx.push({file: 'bubble2', at: it._at, vol: 0.4});
        if (it.t === 'buttons' && it._pickAt) sfx.push({file: 'button', at: it._pickAt, vol: 0.35});
        if (it.t === 'mpesa') sfx.push({file: 'success', at: it._paidAt, vol: 0.4});
        if (it.t === 'handoff') sfx.push({file: 'bubble2', at: it._at + 14, vol: 0.4});
      }
    });
    if (l.line.panel) {
      const p = {...l.line.panel, _at: abs(l, l.line.panel.at), _until: l.next} as Item;
      if (p.newAt !== undefined) p._newAt = abs(l, p.newAt);
      panels.push(p);
      sfx.push({file: 'swish', at: p._at, vol: 0.3});
    }
    (l.line.stickers ?? []).forEach((_, i) => sfx.push({file: 'tick', at: l.from + 14 + i * 8, vol: 0.22}));
  });
  // hook: the phone already shows the start of the conversation (like the reference), cleared at STEP 1
  const hookL = tl[0];
  const firstStep = tl.find((l) => l.line.step);
  if (firstStep) {
    const preview = chat.filter((c) => c._at < (tl[3]?.from ?? hookL.next) && ['out', 'in', 'buttons', 'media', 'outimg'].includes(c.t)).slice(0, 3);
    preview.forEach((c, k) => {
      const at = hookL.from + 10 + k * 8;
      chat.push({...c, _at: at, _pickAt: undefined, _hideAt: firstStep.from - 2});
    });
    chat.sort((a, b) => a._at - b._at);
  }
  const ctaLine = tl.find((l) => l.line.cta)!;
  sfx.push({file: 'swish', at: ctaLine.from - 4, vol: 0.35});
  return {tl, total, chat, sheets, panels, sfx, caps: buildCaps(tl, voice), ctaAt: ctaLine.from - 4};
};

export const stepVideoFrames = (data: VideoData, voice: VoiceData) => timeline(data, voice).total;

export const StepVideo: React.FC<{data: VideoData; voice: VoiceData}> = ({data, voice}) => {
  const f = useCurrentFrame();
  const P = React.useMemo(() => plan(data, voice), [data, voice]);
  const hook = P.tl[0];
  const stepX = [150, 930];
  return (
    <AbsoluteFill>
      <Background />
      <Phone f={f} data={data} chat={P.chat} sheets={P.sheets} hidden={P.ctaAt} />
      {/* hook: who it's for */}
      {data.kinds.map(([label, icon], i) => (
        <Sticker key={`k${i}`} f={f} at={hook.from + 8 + i * 6} until={hook.next} x={[150, 930, 160][i]} y={[760, 720, 1130][i]} rot={[-8, 8, 7][i]} label={label} icon={icon} />
      ))}
      {P.tl.map((l, li) =>
        (l.line.stickers ?? []).map(([label, icon, side], i) => (
          <Sticker key={`s${li}${i}`} f={f} at={l.from + 14 + i * 8} until={l.next} x={stepX[side]} y={side ? 1170 : 780} rot={side ? 7 : -7} label={label} icon={icon} lime={side === 1} />
        )),
      )}
      {P.panels.map((p, i) => (
        <Panel key={i} f={f} it={p} />
      ))}
      {P.tl.map((l, i) =>
        l.line.cta ? null : (
          <Headline key={i} f={f} at={l.from - 2} until={l.next} text={l.line.headline ?? ''} size={l.line.step ? 74 : 72} step={l.line.step} />
        ),
      )}
      <Close f={f} at={P.ctaAt} data={data} />
      <Caption f={f} caps={P.caps} />
      {P.tl.map((l) => (
        <Sequence key={`vo${l.line.id}`} from={l.from} durationInFrames={Math.ceil(l.vo * FPS) + 6} layout="none">
          <Html5Audio src={staticFile(`assets/audio/steps/${data.id}/${l.line.id}.mp3`)} />
        </Sequence>
      ))}
      {P.sfx.map((s, i) => (
        <Sequence key={`fx${i}`} from={Math.max(0, s.at)} durationInFrames={40} layout="none">
          <Html5Audio src={staticFile(`assets/audio/lib/${s.file}.mp3`)} volume={s.vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

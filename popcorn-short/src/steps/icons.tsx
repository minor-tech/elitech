// Simple original line icons for the step-explainer stickers (64x64, ink stroke, one accent fill).
import React from 'react';

export const INK = '#0E1210';
const P: React.FC<{children: React.ReactNode; size?: number}> = ({children, size = 64}) => (
  <svg width={size} height={size} viewBox="0 0 64 64" fill="none" stroke={INK} strokeWidth={4.5} strokeLinejoin="round" strokeLinecap="round">
    {children}
  </svg>
);

const TOOTH = 'M20 8c-8 0-12 7-11 15 1 7 4 11 5 18 1 8 2 15 6 15 4 0 4-12 12-12s8 12 12 12c4 0 5-7 6-15 1-7 4-11 5-18 1-8-3-15-11-15-6 0-8 3-12 3s-6-3-12-3z';

const ICONS: Record<string, React.FC<{size?: number}>> = {
  tooth: ({size}) => (
    <P size={size}>
      <path d={TOOTH} fill="#fff" />
    </P>
  ),
  scissors: ({size}) => (
    <P size={size}>
      <circle cx="16" cy="46" r="8" fill="#FFB4C8" />
      <circle cx="48" cy="46" r="8" fill="#FFB4C8" />
      <path d="M21 40 46 8M43 40 18 8" />
    </P>
  ),
  polish: ({size}) => (
    <P size={size}>
      <rect x="25" y="4" width="14" height="18" rx="3" fill={INK} />
      <path d="M16 30c0-5 4-8 8-8h16c4 0 8 3 8 8v22c0 4-3 8-8 8H24c-5 0-8-4-8-8z" fill="#FF6B9A" />
    </P>
  ),
  comb: ({size}) => (
    <P size={size}>
      <rect x="6" y="14" width="52" height="14" rx="5" fill="#9AD0FF" />
      <path d="M12 28v22M20 28v22M28 28v22M36 28v22M44 28v22M52 28v22" />
    </P>
  ),
  moon: ({size}) => (
    <P size={size}>
      <path d="M44 8a24 24 0 1 0 14 34A20 20 0 0 1 44 8z" fill="#FFE27A" />
    </P>
  ),
  bolt: ({size}) => (
    <P size={size}>
      <path d="M36 4 12 36h16l-4 24 24-34H32z" fill="#fff" />
    </P>
  ),
  tag: ({size}) => (
    <P size={size}>
      <path d="M6 30V8h22l30 30-22 22z" fill="#FFE27A" />
      <circle cx="18" cy="20" r="4" />
    </P>
  ),
  photo: ({size}) => (
    <P size={size}>
      <rect x="6" y="12" width="52" height="42" rx="8" fill="#B8E3FF" />
      <path d="M6 46l16-16 12 12 8-8 16 16" />
      <circle cx="44" cy="24" r="4" fill="#FFE27A" />
    </P>
  ),
  calendar: ({size}) => (
    <P size={size}>
      <rect x="6" y="10" width="52" height="46" rx="8" fill="#fff" />
      <path d="M6 24h52M20 4v12M44 4v12" />
      <path d="M22 38l7 7 13-13" stroke="#1FA855" />
    </P>
  ),
  check: ({size}) => (
    <P size={size}>
      <circle cx="32" cy="32" r="26" fill="#9EF0B8" />
      <path d="M20 33l8 8 16-17" />
    </P>
  ),
  shield: ({size}) => (
    <P size={size}>
      <path d="M32 4 8 12v18c0 15 10 25 24 30 14-5 24-15 24-30V12z" fill="#B8E3FF" />
      <path d="M22 32l7 7 13-14" />
    </P>
  ),
  bell: ({size}) => (
    <P size={size}>
      <path d="M14 46h36l-5-8V26a13 13 0 0 0-26 0v12z" fill="#FFE27A" />
      <path d="M26 52a6 6 0 0 0 12 0" />
    </P>
  ),
  heart: ({size}) => (
    <P size={size}>
      <path d="M32 56S6 40 6 22a13 13 0 0 1 26-4 13 13 0 0 1 26 4c0 18-26 34-26 34z" fill="#FF8FA8" />
    </P>
  ),
  users: ({size}) => (
    <P size={size}>
      <circle cx="24" cy="22" r="10" fill="#FFD6A8" />
      <path d="M6 56c0-10 8-18 18-18s18 8 18 18" fill="#9AD0FF" />
      <circle cx="46" cy="24" r="7" />
      <path d="M46 36c7 0 12 6 12 14" />
    </P>
  ),
  fire: ({size}) => (
    <P size={size}>
      <path d="M32 4c4 12 18 18 18 34a18 18 0 0 1-36 0c0-9 5-14 9-18 0 6 3 10 7 10-2-10 0-18 2-26z" fill="#FF8A3D" />
    </P>
  ),
  chat: ({size}) => (
    <P size={size}>
      <path d="M8 12h48v32H26l-12 10v-10H8z" fill="#9EF0B8" />
      <path d="M18 24h28M18 32h18" />
    </P>
  ),
  clipboard: ({size}) => (
    <P size={size}>
      <rect x="10" y="10" width="44" height="50" rx="6" fill="#fff" />
      <rect x="22" y="4" width="20" height="12" rx="4" fill="#FFE27A" />
      <path d="M20 30h24M20 40h24M20 50h14" />
    </P>
  ),
  pin: ({size}) => (
    <P size={size}>
      <path d="M32 60S12 38 12 24a20 20 0 0 1 40 0c0 14-20 36-20 36z" fill="#FF6B6B" />
      <circle cx="32" cy="24" r="7" fill="#fff" />
    </P>
  ),
  star: ({size}) => (
    <P size={size}>
      <path d="M32 4l8 18 20 2-15 13 5 20-18-11-18 11 5-20L4 24l20-2z" fill="#FFD23F" />
    </P>
  ),
  house: ({size}) => (
    <P size={size}>
      <path d="M6 30 32 8l26 22" />
      <path d="M12 26v30h40V26" fill="#FFE8C2" />
      <rect x="26" y="38" width="12" height="18" fill="#9AD0FF" />
    </P>
  ),
  bag: ({size}) => (
    <P size={size}>
      <path d="M22 22v-6a10 10 0 0 1 20 0v6" />
      <path d="M8 22h48l-4 36H12z" fill="#E9C49A" />
    </P>
  ),
  shoe: ({size}) => (
    <P size={size}>
      <path d="M6 44V24h14c2 8 10 10 18 12l16 4c4 1 6 4 6 8v4H6z" fill="#FF8FA8" />
      <path d="M6 48h54" />
    </P>
  ),
  perfume: ({size}) => (
    <P size={size}>
      <rect x="26" y="6" width="12" height="10" rx="2" fill={INK} />
      <rect x="12" y="18" width="40" height="40" rx="10" fill="#D7C3FF" />
      <path d="M24 34h16" />
    </P>
  ),
  truck: ({size}) => (
    <P size={size}>
      <rect x="4" y="16" width="34" height="28" rx="3" fill="#FFE27A" />
      <path d="M38 26h12l10 10v8H38z" fill="#9AD0FF" />
      <circle cx="16" cy="48" r="6" fill="#fff" />
      <circle cx="48" cy="48" r="6" fill="#fff" />
    </P>
  ),
};

export const Icon: React.FC<{name: string; size?: number}> = ({name, size}) => {
  const C = ICONS[name] ?? ICONS.check;
  return <C size={size} />;
};
export const ToothPath = TOOTH;

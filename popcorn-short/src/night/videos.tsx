import React from 'react';
import {NData, NVoice, Night, timeline} from './Night';
import scripts from './data/scripts.json';
import salonV from './data/salon.voice.json';

const I = (id: string, n: number) => `assets/night/${id}/style${n}.jpg`;
const salon: NData = {
  id: 'salon', cta: 'SALON', clock: '11:47 PM', clockLost: '11:52 PM', price: '4,500', who: 'Amina', ask: 'Can I book knotless braids for Saturday?', lost: 'Never mind, found another salon',
  options: [{img: I('salon', 0), name: 'Knotless braids', price: 'KSh 4,500'}, {img: I('salon', 1), name: 'Afro puffs', price: 'KSh 1,500'}, {img: I('salon', 2), name: 'Sleek bob', price: 'KSh 3,000'}],
  pickLabel: 'styles', days: ['Thu 12', 'Fri 13', 'Sat 14', 'Sun 15'], day: 2, time: '10:00 AM', pay: 'KSh 500', shop: 'Glow Studio', booked: 'Amina · Sat 10:00 AM',
  missed: [['9:14 PM', 'How much for braids?'], ['9:40 PM', 'Are you open tomorrow?'], ['10:05 PM', 'Hi 👋'], ['10:31 PM', 'Price for gel nails?'], ['11:02 PM', 'Do you do dreadlocks?'], ['11:47 PM', 'Can I book Saturday?'], ['12:10 AM', 'Hello??'], ['12:26 AM', 'Is anyone there?']],
  frames: {ring: 96, asleep: 60, street: 120, answer: 66, asleep2: 72, morning: 100}, hl: ['styles', 'price', 'free', 'saturday'],
};
const mk = (d: NData, v: unknown) => {
  const voice = v as NVoice;
  const text = Object.fromEntries((scripts as any)[d.id].lines.map((l: {id: string; text: string}) => [l.id, l.text])) as Record<string, string>;
  return {C: (() => <Night d={d} v={voice} text={text} />) as React.FC, frames: timeline(voice).total};
};
export const NIGHT_VIDEOS = {NightSalon: mk(salon, salonV)};

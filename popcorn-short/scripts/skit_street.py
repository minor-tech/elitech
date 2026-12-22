"""Synthesized Nairobi side-street bed: road rumble, a passing motorbike, hoot, birds, wind on the phone mic."""
import numpy as np, subprocess, pathlib
from scipy.signal import butter, sosfilt
R=44100; d=32; t=np.arange(R*d)/R; g=np.random.default_rng(8); bp=lambda x,a,b:sosfilt(butter(2,[a,b],'bandpass',fs=R,output='sos'),x); n=lambda:g.normal(0,1,len(t))
x=bp(n(),60,420)*.5*(1+.35*np.sin(t*.31))+bp(n(),900,3200)*.05+bp(n(),30,120)*.35*(np.sin(t*.7)>.2)*np.abs(np.sin(t*.7))
for c,f0 in((5.5,92),(19,78)):
    e=np.exp(-((t-c)/1.7)**2); f=f0*(1+.10*np.tanh((c-t)*1.4)); x+=np.tanh(2.5*np.sin(2*np.pi*np.cumsum(f)/R)+1.2*np.sin(4*np.pi*np.cumsum(f)/R))*e*.30
for c in(9.3,9.75,23.1): e=((t>c)&(t<c+.28))*1.; x+=(np.sin(2*np.pi*415*t)+np.sin(2*np.pi*522*t))*e*.045
for _ in range(34):
    c=g.uniform(0,d-1); q=t-c; m=(q>0)&(q<.11); x+=np.where(m,np.sin(2*np.pi*(3100+1500*np.sin(q*60))*q)*np.sin(np.pi*q/.11),0)*g.uniform(.01,.05)
x=x/np.abs(x).max()*.8; o=pathlib.Path(__file__).resolve().parent.parent/'public/assets/audio/skit/street.mp3'
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(R),'-ac','1','-i','-','-codec:a','libmp3lame','-q:a','3',str(o)],input=(x*32767).astype('<i2').tobytes(),check=True); print('street ok')

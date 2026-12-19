import React from 'react';
import {StepVideo, VideoData, VoiceData, stepVideoFrames} from './StepVideo';
import salon from './data/salon.json';
import salonV from './data/salon.voice.json';
import dental from './data/dental.json';
import dentalV from './data/dental.voice.json';
import realestate from './data/realestate.json';
import realestateV from './data/realestate.voice.json';
import designer from './data/designer.json';
import designerV from './data/designer.voice.json';

const mk = (d: unknown, v: unknown) => {
  const data = d as VideoData;
  const voice = v as VoiceData;
  const C: React.FC = () => <StepVideo data={data} voice={voice} />;
  return {C, frames: stepVideoFrames(data, voice)};
};
export const STEP_VIDEOS = {
  StepsSalon: mk(salon, salonV),
  StepsDental: mk(dental, dentalV),
  StepsRealEstate: mk(realestate, realestateV),
  StepsDesigner: mk(designer, designerV),
};

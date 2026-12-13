import React from 'react';
import {Composition} from 'remotion';
import {Reel} from './Reel';
import type {Timeline} from './types';

const example: Timeline = {duration: 4, scenes: [], titles: [], subtitles: [], safeZone: true};

export const Root: React.FC = () => (
  <Composition
    id="Reel"
    component={Reel as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={120}
    defaultProps={example as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: Math.max(1, Math.ceil(((props as unknown as Timeline).duration || 4) * 30))})}
  />
);

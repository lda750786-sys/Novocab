import React from 'react';
import {Composition} from 'remotion';
import CoolAnimation from './CoolAnimation';

export default function RemotionRoot() {
  return (
    <>
      <Composition
        id="CoolAnimation"
        component={CoolAnimation}
        durationInFrames={150}
        fps={30}
        width={1280}
        height={720}
      />
    </>
  );
}

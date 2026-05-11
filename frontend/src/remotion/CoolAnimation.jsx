import React from 'react';
import {useCurrentFrame, spring, interpolate} from 'remotion';

const CoolAnimation = () => {
  const frame = useCurrentFrame();
  const progress = spring({frame, fps: 30});
  const scale = interpolate(progress, [0, 1], [0.6, 1.05]);
  const rotate = interpolate(progress, [0, 1], [-12, 0]);

  return (
    <div style={{flex: 1, background: '#0b1020', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <div
        style={{
          width: 900,
          height: 300,
          borderRadius: 30,
          background: 'linear-gradient(90deg,#8b5cf6 0%, #06b6d4 100%)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          transform: `scale(${scale}) rotate(${rotate}deg)`,
          color: '#fff',
          fontSize: 96,
          fontWeight: 800,
          boxShadow: '0 30px 60px rgba(0,0,0,0.5)'
        }}
      >
        炫酷动画
      </div>
    </div>
  );
};

export default CoolAnimation;

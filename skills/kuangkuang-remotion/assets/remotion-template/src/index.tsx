import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {Replica} from './Replica';
import {content} from './content';

const Root: React.FC = () => <Composition id="StyleSample" component={Replica}
  width={content.width} height={content.height} fps={content.fps}
  durationInFrames={content.durationInFrames}/>;
registerRoot(Root);

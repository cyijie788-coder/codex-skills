import {bundle} from '@remotion/bundler';
import {selectComposition, renderMedia, renderStill} from '@remotion/renderer';
import path from 'node:path';
import fs from 'node:fs';

const root = process.cwd();
const out = path.join(root,'out');
fs.mkdirSync(out,{recursive:true});
const serveUrl = await bundle({entryPoint:path.join(root,'src/index.tsx'),publicDir:path.join(root,'public')});
const composition = await selectComposition({serveUrl,id:'StyleSample'});
if(process.argv.includes('--stills')) {
  for(const frame of [75,180,250,350,470]) {
    await renderStill({serveUrl,composition,frame,output:path.join(out,`frame-${frame}.png`)});
    console.log(`Verified still: ${frame}`);
  }
} else {
  let last=-1;
  await renderMedia({serveUrl,composition,codec:'h264',crf:18,audioCodec:'aac',audioBitrate:'192k',
    outputLocation:path.join(out,'升学剪辑样式-独立素材样板-v1.mp4'),concurrency:4,
    onProgress:({progress})=>{const pct=Math.floor(progress*10)*10;if(pct!==last){last=pct;console.log(`Render ${pct}%`);}}});
  console.log('Render completed.');
}

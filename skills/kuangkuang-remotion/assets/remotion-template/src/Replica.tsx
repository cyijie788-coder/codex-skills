import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, Sequence, continueRender, delayRender, interpolate,
  staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {content} from './content';

const cream = '#eee5a2';
const ivory = '#f3f2df';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.16, 0.82, 0.23, 1);
const position = (left: number, top: number, width?: number, height?: number): React.CSSProperties =>
  ({position: 'absolute', left, top, width, height});
const shadow = '3px 5px 2px #0009';
const timeAlpha = (f: number, from: number, to: number, fade = 7) =>
  interpolate(f, [from, from + fade, to - fade, to], [0, 1, 1, 0], clamp);

// Seeded vector star field. No pixels are taken from the style-reference video.
const stars = (() => {
  let state = 73611;
  const rand = () => { state = (state * 1664525 + 1013904223) >>> 0; return state / 4294967296; };
  return Array.from({length: 10500}, (_, id) => {
    const y = rand() * 2120;
    const band = rand() < .72;
    const x = band ? 550 + (y - 1060) * -.15 + (rand() + rand() + rand() - 1.5) * 430 : rand() * 1280;
    const large = rand() > .9985;
    return {id, x, y, r: large ? 1.7 + rand() * 1.1 : .25 + rand() * .95, alpha: .14 + rand() * .70, large};
  });
})();

const StarField: React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: '#02080b', overflow: 'hidden'}}>
    <svg width="1280" height="2120" viewBox="0 0 1280 2120"
      style={{position: 'absolute', left: -100, top: -100, transform: `translateY(${-f * .018}px) scale(1.01)`}}>
      <defs>
        <filter id="nebula"><feTurbulence type="fractalNoise" baseFrequency=".006 .004" numOctaves="5" seed="34"/>
          <feColorMatrix values="0 0 0 0 .23  0 0 0 0 .31  0 0 0 0 .38  0 0 0 1.4 -.43"/></filter>
        <radialGradient id="band"><stop offset="0" stopColor="white"/><stop offset=".55" stopColor="white" stopOpacity=".4"/><stop offset="1" stopColor="white" stopOpacity="0"/></radialGradient>
        <mask id="cloud-mask"><ellipse cx="610" cy="1030" rx="320" ry="1600" transform="rotate(12 610 1030)" fill="url(#band)"/></mask>
        <filter id="glow"><feGaussianBlur stdDeviation="2"/></filter>
      </defs>
      <rect width="1280" height="2120" opacity=".78" filter="url(#nebula)" mask="url(#cloud-mask)"/>
      {stars.map(s => <circle key={s.id} cx={s.x} cy={s.y} r={s.r} opacity={s.alpha} fill={s.large ? '#dfecff' : '#bacdd3'}/>)}
      {stars.filter(s => s.large).map(s => <circle key={s.id} cx={s.x} cy={s.y} r={s.r * 2} fill="#a7ceeb" opacity=".21" filter="url(#glow)"/>)}
    </svg>
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 50%,transparent 35%,#0006 100%)'}}/>
  </AbsoluteFill>;
};

const Building: React.FC<{size?: number}> = ({size = 82}) => <svg width={size} height={size} viewBox="0 0 100 100">
  <path d="M14 92V36h24V11h37v35h13v46" fill="#c3a85d" stroke="#f5db8c" strokeWidth="3"/>
  {[25,48,65,80].map((x, i) => <g key={x}>{[48,63,78].map(y => <rect key={y} x={x - 4} y={i === 1 || i === 2 ? y - 21 : y} width="7" height="9" fill="#456b82"/>)}</g>)}
  <path d="M7 94h87" stroke="#f5db8c" strokeWidth="4"/>
</svg>;

const TopicBadge: React.FC<{second: boolean}> = ({second}) => <div style={{...position(32, 90, 368, 134),
  border: `2px solid ${ivory}`, borderRadius: 39, background: 'linear-gradient(110deg,#405a87,#5eafb5)',
  display: 'flex', alignItems: 'center', gap: 18, padding: '12px 20px', boxSizing: 'border-box'}}>
  <Building/>
  <div><div style={{fontSize: 48, color: '#eef2e6', whiteSpace: 'nowrap', transform: 'skewX(-8deg)', textShadow: '3px 3px 3px #18383f'}}>{second ? '国家管网' : '华电煤业'}</div>
    <div style={{fontFamily: 'Arial', fontSize: 17, textAlign: 'center', color: '#c3d9db', marginTop: 7}}>{second ? 'PipeChina' : 'HUADIAN COAL'}</div></div>
</div>;

const GoldCard: React.FC<{text: string; emoji?: string; x: number; y: number; w?: number; h?: number; from: number; to: number; font?: number; red?: boolean}> =
  ({text, emoji, x, y, w = 364, h = 184, from, to, font = 76, red}) => {
  const f = useCurrentFrame();
  if (f < from || f >= to) return null;
  const enter = interpolate(f, [from, from + 9], [0, 1], {...clamp, easing: ease});
  return <div style={{...position(x, y, w, h), opacity: timeAlpha(f, from, to, 6),
    transform: `perspective(1400px) rotateY(${(1 - enter) * -76}deg) scale(${.94 + .06 * enter})`,
    transformOrigin: 'left center', borderRadius: 24, border: '2px solid #c9b5c9',
    background: red ? 'linear-gradient(145deg,#4c0e17,#bd3d3f)' : 'linear-gradient(125deg,#ee7848,#a74648 42%,#29104b)',
    boxShadow: '0 4px 10px #0006', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
    <div style={{...position(7, 7, w - 18, h - 18), borderRadius: 18, border: '2px dashed #e7c7b77a'}}/>
    <div style={{fontFamily:'PingFang SC, sans-serif',fontWeight:500,color: cream, fontSize: font, textShadow: shadow, transform: 'skewX(-8deg) scaleX(.92)', whiteSpace: 'nowrap', marginRight: emoji ? 67 : 0}}>{text}</div>
    {emoji && <span style={{position: 'absolute', right: 19, bottom: 21, fontSize: 83, filter: 'drop-shadow(2px 5px 3px #0005)'}}>{emoji}</span>}
  </div>;
};

const Paper: React.FC<{from: number; to: number; children: React.ReactNode}> = ({from, to, children}) => {
  const f = useCurrentFrame();
  if (f < from || f >= to) return null;
  const e = interpolate(f, [from, from + 10], [0, 1], {...clamp, easing: ease});
  return <div style={{...position(92, 270, 896, 860), background: '#fcfff5', borderRadius: 73,
    border: '3px solid #f7f5d5', boxShadow: '0 0 16px #fffca76b', overflow: 'hidden',
    opacity: timeAlpha(f, from, to, 6), transform: `perspective(1500px) rotateY(${(1-e)*-78}deg) scale(${.96+.04*e})`,
    transformOrigin: 'right center'}}>{children}</div>;
};

const Yellow: React.FC<{text: string; top: number; from: number}> = ({text, top, from}) => {
  const f = useCurrentFrame();
  if (f < from) return null;
  const e = interpolate(f, [from, from+5], [1.12, 1], clamp);
  return <div style={{position: 'absolute', right: 36, top, color: '#fff139', fontSize: 78, whiteSpace: 'nowrap',
    fontFamily:'PingFang SC, sans-serif',fontWeight:600, transform: `skewX(-9deg) scale(${e})`}}>
    <span style={{WebkitTextStroke:'15px white',paintOrder:'stroke fill'}}>{text}</span>
    <span style={{position:'absolute',left:0,top:0,WebkitTextStroke:'8px #171811',paintOrder:'stroke fill'}}>{text}</span>
  </div>;
};

const Boards: React.FC = () => {
  const f = useCurrentFrame();
  const chapterFlash = f >= 124 && f < 155;
  return <>
    <GoldCard text="华电煤业" emoji="🏭" x={138} y={362} w={804} from={0} to={125} font={111}/>
    <GoldCard text="专业不限" emoji="🎓" x={138} y={596} from={58} to={125} font={59}/>
    <GoldCard text="岗位选择" emoji="📋" x={578} y={596} from={66} to={125} font={59}/>
    {chapterFlash && <div style={{...position(55, 350, 970, 600), textAlign: 'center', color: cream,
      opacity: timeAlpha(f, 124, 155, 5), transform: `scale(${interpolate(f,[124,134],[1.3,1],clamp)})`, textShadow: '0 0 20px #ffffae60'}}>
      <div style={{fontSize: 230, lineHeight: 1}}>2</div>
      <div style={{fontSize: 65, marginTop: 18, transform: 'skewX(-7deg)'}}>中国石油天然气管网集团</div>
      <div style={{fontFamily: 'Arial', fontSize: 20, marginTop: 18}}>China Oil & Gas Pipeline Network Corporation</div>
    </div>}
    <Paper from={152} to={240}>
      <div style={{background:'linear-gradient(110deg,#e67863,#cf3344)', color:'#fff',fontSize:39, textAlign:'center', width:500, margin:'30px auto',borderRadius:14,padding:'11px 0'}}>央企 · 国家管网</div>
      <div style={{textAlign:'center',color:'#344650',fontSize:50,marginTop:73}}>中国石油天然气</div>
      <div style={{textAlign:'center',color:'#344650',fontSize:64,marginTop:12}}>管网集团</div>
      <div style={{textAlign:'center',fontSize:150,marginTop:35}}>🏭</div>
      <div style={{position:'absolute',left:80,right:80,bottom:107,borderTop:'3px solid #d4dae1',paddingTop:32,color:'#71808b',fontSize:33}}>中国石油天然气管网集团有限公司</div>
      <Yellow text="国家管网" top={530} from={204}/>
    </Paper>
    <GoldCard text="七险两金" x={265} y={531} w={550} h={277} from={240} to={273} font={110} red/>
    <Paper from={273} to={399}>
      <div style={{background:'linear-gradient(#ff9b8b,#e95a65)',color:'#fff',fontSize:42,width:500,margin:'24px auto 0',padding:'14px 0',textAlign:'center',borderRadius:16}}>就业信息</div>
      <div style={{margin:'47px 38px',padding:'37px 24px',background:'#f0edfb',borderRadius:30,height:570}}>
        <div style={{display:'flex',justifyContent:'space-around',marginTop:15}}>{['🛡️','🏢','📑'].map((icon,i)=><div key={icon} style={{textAlign:'center',color:'#526876',fontSize:28}}><div style={{width:160,height:160,borderRadius:90,background:'#fff',border:'3px solid #aac7d5',fontSize:90,display:'grid',placeItems:'center',marginBottom:20}}>{icon}</div>{['七险两金','录用形式','岗位信息'][i]}</div>)}</div>
        <div style={{height:2,background:'#dcd7ea',marginTop:52}}/>
        <div style={{fontSize:33,color:'#8794a4',lineHeight:2.1,marginTop:25}}>华电煤业集团<br/>中国石油天然气管网集团</div>
      </div>
      <Yellow text="正式编制" top={400} from={278}/>
      <Yellow text="铁饭碗" top={540} from={336}/>
    </Paper>
    <GoldCard text="如何报名" emoji="📝" x={185} y={362} w={710} h={220} from={399} to={513} font={103}/>
    {f >= 453 && <div style={{...position(210,650,660,430),textAlign:'center', color:cream,
      opacity:interpolate(f,[453,458],[0,1],clamp),transform:`scale(${interpolate(f,[453,460],[.6,1],{...clamp,easing:ease})})`}}>
      <div style={{fontSize:53,transform:'skewX(-9deg)',textShadow:shadow}}>留言数字</div>
      <div style={{fontSize:240,lineHeight:1.15,textShadow:'0 0 22px #e9d77366'}}>3</div>
    </div>}
  </>;
};

const Presenter: React.FC = () => <>
  <div style={{...position(328,1264,424,424),borderRadius:40,border:'4px solid #f1f0e7',boxSizing:'border-box',overflow:'hidden',background:'#63766e'}}>
    <OffthreadVideo src={staticFile(content.presenter)} muted style={{width:'100%',height:'100%',objectFit:'cover'}}/>
  </div>
  <div style={{...position(417,1653,246,76),display:'grid',placeItems:'center',borderRadius:8,border:'3px solid #d7e3e2',background:'#ddfbff',boxShadow:'0 0 3px #000a'}}>
    <span style={{fontSize:33,fontFamily:'PingFang SC,sans-serif',fontWeight:600,color:'#07141a',transform:'skewX(-8deg)'}}>{content.presenterLabel}</span>
  </div>
</>;

const Subtitles: React.FC = () => {
  const f=useCurrentFrame(); const {fps}=useVideoConfig();
  const line=content.subtitles.find(([a,b])=>f>=Math.round(a*fps)&&f<Math.round(b*fps));
  if(!line) return null;
  const font=Math.min(69,910 / (line[2].length*.91));
  return <div style={{...position(30,1171,1020,85),display:'flex',justifyContent:'center',alignItems:'center'}}>
    <span style={{fontFamily:'PingFang SC, sans-serif',fontWeight:600,color:'#fff',fontSize:font,whiteSpace:'nowrap',WebkitTextStroke:'7px #050909',paintOrder:'stroke fill',
      transform:'skewX(-10deg) scaleX(.82)',textShadow:'2px 4px 4px #000b'}}>{line[2]}</span>
  </div>;
};

const ProgressRail: React.FC = () => {
  const f=useCurrentFrame();
  return <div style={{...position(0,1802,1080,118),background:'#000',display:'flex'}}>
    {content.chapters.map((label,i)=><div key={label} style={{position:'relative',width:540,display:'grid',placeItems:'center',borderRight:i===0?'7px solid white':undefined,boxSizing:'border-box',overflow:'hidden'}}>
      <div style={{position:'absolute',left:0,top:0,bottom:0,width:`${i===0?Math.min(100,f/124*100):Math.max(0,(f-124)/(513-124)*100)}%`,background:'#8a8b8b'}}/>
      <span style={{zIndex:1,fontSize:53,color:'#fff',transform:'skewX(-10deg)',textShadow:'3px 3px 2px #000a'}}>{label}</span>
    </div>)}
  </div>;
};

export const Replica: React.FC = () => {
  const f=useCurrentFrame();
  const [fontHandle]=useState(()=>delayRender('Load project font'));
  useEffect(()=>{
    let cancelled=false;
    const font=new FontFace('DouyinSample',`url(${staticFile('DouyinSansBold.ttf')})`);
    font.load().then(loaded=>{document.fonts.add(loaded);if(!cancelled)continueRender(fontHandle);}).catch(()=>continueRender(fontHandle));
    return ()=>{cancelled=true};
  },[fontHandle]);
  return <AbsoluteFill style={{fontFamily:'DouyinSample, PingFang SC, sans-serif',overflow:'hidden'}}>
    <StarField/>
    <TopicBadge second={f>=124}/>
    <Boards/>
    <Presenter/>
    <Subtitles/>
    <ProgressRail/>
    <Audio src={staticFile(content.narration)} volume={.82}/>
    {[0,58,66,124,152,240,273,399,453].map(start=><Sequence key={start} from={start} durationInFrames={9} layout="none"><Audio src={staticFile('transition.wav')} volume={.24}/></Sequence>)}
  </AbsoluteFill>;
};

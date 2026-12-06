import {PcmSegmenter,PROFILE} from './segmenter.mjs';
const assert=(v,msg)=>{if(!v)throw Error(msg);};
const frame=(amplitude)=>Int16Array.from({length:320},(_,i)=>i%2?amplitude:-amplitude);
const quiet=frame(0),voice=frame(5000);
function feed(s,frames,a){let out=[];for(let i=0;i<frames;i++)out.push(...s.push(a));return out;}
function verify(rows){
  for(let i=0;i<rows.length;i++){
    const r=rows[i];assert(r.id===i,'sequence');assert(r.pcm.length===r.endSample-r.startSample,'sample length');
    assert(r.pcm.length<=PROFILE.maximum*PROFILE.frame,'bound');
    assert(r.detectedAtSample>=r.endSample,'decision clock');
    if(i)assert(rows[i-1].endSample<=r.startSample,'overlap');
  }
}
function signature(rows){return JSON.stringify(rows.map(({pcm,...r})=>({...r,length:pcm.length,first:pcm[0],last:pcm.at(-1)})));}
export function runCases(){
  const start=performance.now();
  const s=new PcmSegmenter();
  assert(feed(s,150,quiet).length===0,'silence emitted');
  let rows=feed(s,100,voice);rows.push(...feed(s,18,quiet));
  assert(rows.length===1&&rows[0].reason==='silence','end pause');
  assert(rows[0].startSample===142*320,'pre-roll');assert(rows[0].endSample===257*320,'tail trim');verify(rows);
  const short=s.reset();assert(feed(s,3,voice).concat(feed(s,18,quiet)).length===0,'brief noise accepted');
  s.reset();const natural=[...feed(s,195,voice),...feed(s,6,quiet)];
  assert(natural.length===1&&natural[0].reason==='natural-pause','natural break');verify(natural);
  s.reset();const continuous=feed(s,600,voice);continuous.push(...s.finish());
  assert(continuous.length===3,'continuous coverage');verify(continuous);
  assert(continuous[0].reason==='maximum'&&continuous[1].reason==='maximum','maximum bound');
  assert(continuous[0].startSample===0&&continuous.at(-1).endSample===600*320,'continuous source lost');
  assert(continuous.every((r,i)=>!i||r.startSample===continuous[i-1].endSample),'continuous gap');
  const a=new PcmSegmenter(),b=new PcmSegmenter();
  const input=new Int16Array(150*320);
  for(let i=12*320;i<100*320;i++)input[i]=i%2?5000:-5000;
  let x=[],y=[];for(let i=0;i<input.length;i+=320)x.push(...a.push(input.subarray(i,i+320)));
  for(let i=0;i<input.length;i+=137)y.push(...b.push(input.subarray(i,i+137)));
  assert(signature(x)===signature(y)&&x.length===1,'chunk-dependent output');
  assert(x[0].pcm.every((v,i)=>v===y[0].pcm[i]),'chunk-dependent PCM');
  const old=a.generation;a.push(voice);a.reset(64000);
  assert(a.generation===old+1&&a.finish().length===0,'stale generation');
  const newer=[...feed(a,100,voice),...feed(a,18,quiet)];
  assert(newer[0].id===0&&newer[0].startSample===64000,'reset clock');
  for(const bad of [new Float32Array(320),new Int16Array(16001)]){
    let rejected=false;try{a.push(bad);}catch{rejected=true;}assert(rejected,'bad PCM accepted');
  }
  const syntheticSeconds=12;
  const speed=new PcmSegmenter();const t=performance.now();feed(speed,600,voice);
  return {outcome:'PASS',cases:8,sampleRate:16000,preRollMs:220,maxSegmentMs:5600,silenceSuppressed:true,continuousSamples:600*320,nonOverlapping:true,arbitraryChunks:true,generationReset:true,syntheticSeconds,processingMs:performance.now()-t,totalTestMs:performance.now()-start};
}

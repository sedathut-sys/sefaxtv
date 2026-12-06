// Real PCM diagnostic using the unchanged 0.46 core. No gating of model input.
import fs from 'node:fs';
import {PcmSegmenter} from '../pilot046/segmenter.mjs';
const bytes=fs.readFileSync(process.argv[2]);
if(bytes.length%2||bytes.length>208000)throw Error('bad PCM');
const data=new Int16Array(bytes.length/2);
for(let i=0;i<data.length;i++)data[i]=bytes.readInt16LE(i*2);
const segmenter=new PcmSegmenter();const rows=[];
for(let i=0;i<data.length;i+=16000)rows.push(...segmenter.push(data.subarray(i,i+16000)));
rows.push(...segmenter.finish());
for(let i=0;i<rows.length;i++){
 const r=rows[i];
 if(r.endSample>data.length||r.startSample<0||r.pcm.length!==r.endSample-r.startSample||
   (i&&rows[i-1].endSample>r.startSample)||!r.pcm.every((v,j)=>v===data[r.startSample+j]))throw Error('PCM mapping failed');
}
console.log(JSON.stringify({inputSamples:data.length,segments:rows.map(({pcm,...r})=>r),sampleMapping:true}));

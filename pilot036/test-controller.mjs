import assert from 'node:assert/strict';
import {Controller} from './controller.mjs';
let t=0,active=0,max=0,events=[],states=[];
const c=new Controller({clock:()=>t,show:s=>states.push(s),open:(source,emit)=>{
  active++;max=Math.max(max,active);events.push({source,emit});return {close(){active--;}};
}});
const a={url:'a'},b={url:'b'},emit=(...x)=>events.at(-1).emit(...x);
c.select(a);emit('ready');assert.equal(c.state,'ready');t=22000;c.tick();
assert.equal(c.state,'retrying');assert.equal(active,0);t+=1499;c.tick();assert.equal(events.length,1);
t++;c.tick();assert.equal(events.length,2);events[0].emit('proof');assert.equal(c.state,'connecting');
emit('proof');t+=8000;c.tick();assert.equal(c.state,'retrying');t+=4000;c.tick();
assert.equal(events.length,3);emit('error','503');assert.equal(c.state,'exhausted');t+=100000;c.tick();assert.equal(events.length,3);
c.select(a);emit('error');const before=events.length;c.select(b);t+=10000;c.tick();assert.equal(events.length,before+1);assert.equal(c.source,b);
emit('pause');t+=60000;c.tick();assert.equal(c.state,'paused');emit('resume');c.tick();assert.equal(c.state,'ready');emit('proof');assert.equal(c.state,'playing');
for(const reason of ['http-401','http-403','http-404','http-429']){
  c.select(a);emit('denied',reason);const count=events.length;t+=60000;c.tick();assert.equal(events.length,count);assert.equal(active,0);assert.equal(c.state,'denied');
}
c.select(a);emit('manual');t+=60000;c.tick();assert.equal(c.state,'manual');emit('resume');emit('proof');assert.equal(c.state,'playing');
emit('error');c.stop();t+=60000;c.tick();assert.equal(c.state,'idle');assert.equal(active,0);assert.equal(max,1);
const sync=new Controller({clock:()=>t,show:()=>{},open:(s,e)=>{e('denied');return{close(){active--;}};}});
active=1;sync.select(a);assert.equal(active,0);assert.equal(sync.active,null);
console.log('PASS bounded reconnect, startup/stall, stale event, channel replacement, denial, pause/resume, stop, one active driver');

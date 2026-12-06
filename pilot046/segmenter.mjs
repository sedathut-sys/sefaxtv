// Portable, bounded, energy-based speech segmentation for already-authorized PCM.
// No browser APIs, network, model, or OS dependency. Sample clock, not wall-clock.
// Adapted design: DunyaTV v1.7.2 balanced profile. Energy is NOT speech recognition.
export const PROFILE=Object.freeze({rate:16000,frame:320,pre:11,start:3,end:18,preferred:200,preferredPause:6,maximum:280,keep:7,minimum:25});
const P=PROFILE;
export class PcmSegmenter {
  constructor(){this.generation=0;this.reset();}
  reset(startSample=0){
    if(!Number.isSafeInteger(startSample)||startSample<0)throw new RangeError('invalid sample origin');
    this.generation++;this.nextId=0;this.cursor=startSample;this.used=0;
    this.frame=new Int16Array(P.frame);this.pre=new Int16Array(P.pre*P.frame);
    this.active=new Int16Array(P.maximum*P.frame);
    this.preCount=0;this.preWrite=0;this.frames=0;this.run=0;this.quiet=0;this.voiced=0;
    this.startSample=startSample;this.continuation=false;this.noise=-58;
  }
  push(samples){
    if(!(samples instanceof Int16Array)||samples.length>P.rate)throw new RangeError('expected up to 1 second of mono PCM16 at 16 kHz');
    if(!Number.isSafeInteger(this.cursor+samples.length))throw new RangeError('sample clock overflow');
    const out=[];
    for(let i=0;i<samples.length;){
      const n=Math.min(P.frame-this.used,samples.length-i);
      this.frame.set(samples.subarray(i,i+n),this.used);i+=n;this.used+=n;this.cursor+=n;
      if(this.used===P.frame){this.process(out);this.used=0;}
    }
    return out;
  }
  remember(){
    this.pre.set(this.frame,this.preWrite*P.frame);
    this.preWrite=(this.preWrite+1)%P.pre;this.preCount=Math.min(P.pre,this.preCount+1);
  }
  process(out){
    let energy=0;for(let i=0;i<P.frame;i++){const v=this.frame[i]/32768;energy+=v*v;}
    const db=Math.max(-90,10*Math.log10(energy/P.frame));
    const loud=db>=Math.min(-29,Math.max(-45,this.noise+11));
    if(!this.frames){
      if(this.continuation){
        this.continuation=false;
        if(loud){this.active.set(this.frame);this.frames=1;this.voiced=1;this.startSample=this.cursor-P.frame;return;}
      }
      this.remember();
      if(!loud)this.noise=Math.min(-34,Math.max(-70,.985*this.noise+.015*Math.min(db,-32)));
      this.run=loud?this.run+1:0;
      if(this.run<P.start)return;
      this.startSample=this.cursor-this.preCount*P.frame;
      for(let i=0;i<this.preCount;i++){
        const j=(this.preWrite-this.preCount+i+P.pre)%P.pre;
        this.active.set(this.pre.subarray(j*P.frame,(j+1)*P.frame),i*P.frame);
      }
      this.frames=this.preCount;this.voiced=this.run;this.quiet=0;this.preCount=0;this.preWrite=0;this.run=0;
      return;
    }
    this.active.set(this.frame,this.frames*P.frame);this.frames++;
    if(loud){this.voiced++;this.quiet=0;}else this.quiet++;
    if(this.quiet>=P.end)this.complete(out,'silence');
    else if(this.frames>=P.preferred&&this.quiet>=P.preferredPause)this.complete(out,'natural-pause');
    else if(this.frames>=P.maximum)this.complete(out,'maximum');
  }
  complete(out,reason){
    // Trim only surplus detected tail silence. Never recycle an emitted frame as preroll.
    const kept=this.frames-Math.max(0,this.quiet-P.keep);
    if(kept>=P.minimum&&this.voiced>=P.start){
      const length=kept*P.frame;
      out.push({generation:this.generation,id:this.nextId++,startSample:this.startSample,endSample:this.startSample+length,
        detectedAtSample:this.cursor,reason,pcm:this.active.slice(0,length)});
    }
    this.continuation=reason==='maximum';this.frames=0;this.voiced=0;this.quiet=0;this.run=0;this.preCount=0;this.preWrite=0;
  }
  finish(){
    // Explicit finite-source end: no partial-frame audio pretended to be a full frame.
    const out=[];
    if(this.frames)this.complete(out,'end-of-input');
    this.used=0;this.preCount=0;this.preWrite=0;this.run=0;this.continuation=false;
    return out;
  }
}

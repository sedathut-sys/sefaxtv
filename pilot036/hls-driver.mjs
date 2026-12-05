import {Hls} from './vendor/hls.mjs';
import {FrameGate} from '../pilot027/frame-gate.mjs';
export function hlsDriver(host,report,source,emit){
  const v=document.createElement('video');
  v.controls=true;v.muted=true;v.playsInline=true;v.preload='none';
  if(typeof v.requestVideoFrameCallback!=='function'||!Hls.isSupported()){emit('unsupported','mse');return {close(){}};}
  let closed=false,h=null,cb=null,live=false,lastSample=-Infinity;
  const gate=new FrameGate();
  function metrics(){
    let buffer=0;
    for(let i=0;i<v.buffered.length;i++){
      if(v.buffered.start(i)<=v.currentTime&&v.buffered.end(i)>=v.currentTime){
        buffer=v.buffered.end(i)-v.currentTime;break;
      }
    }
    const bw=h.bandwidthEstimate;
    return {bufferSeconds:Math.max(0,buffer),bandwidthKbps:Number.isFinite(bw)&&bw>0?Math.round(bw/1000):null};
  }
  function close(){if(closed)return;closed=true;if(cb!==null)v.cancelVideoFrameCallback(cb);h?.destroy();v.pause();v.removeAttribute('src');v.load();v.remove();report(null);}
  function fail(kind,reason){if(!closed){close();emit(kind,reason);}}
  host.append(v);
  try{
    const policy={default:{maxTimeToFirstByteMs:10000,maxLoadTimeMs:15000,timeoutRetry:null,errorRetry:null}};
    h=new Hls({enableWorker:true,lowLatencyMode:false,capLevelToPlayerSize:true,maxBufferLength:15,backBufferLength:10,
      manifestLoadPolicy:policy,playlistLoadPolicy:policy,fragLoadPolicy:policy});
    h.on(Hls.Events.ERROR,(_,d)=>{
      if(closed)return;
      const code=d?.response?.code;
      if([401,403,404,410,429,451].includes(code)){fail('denied','http-'+code);return;}
      if(d.fatal){
        if(d.type===Hls.ErrorTypes.NETWORK_ERROR||d.type===Hls.ErrorTypes.MEDIA_ERROR)fail('error',code?'http-'+code:'hls-'+d.type);
        else fail('unsupported','hls-'+d.type);
      }
    });
    h.on(Hls.Events.LEVEL_LOADED,(_,d)=>{if(closed)return;if(d.details?.live!==true){fail('unsupported','not-live');return;}live=true;});
    h.on(Hls.Events.MANIFEST_PARSED,()=>{if(closed)return;emit('ready');v.play().catch(()=>{if(!closed&&v.paused)emit('manual');});});
    v.addEventListener('error',()=>fail('error','media'));
    v.addEventListener('pause',()=>{if(!closed){gate.reset();report(null);emit('pause');}});
    v.addEventListener('play',()=>{if(!closed){gate.reset();report(null);emit('resume');}});
    for(const ev of ['seeking','waiting','ended'])v.addEventListener(ev,()=>{if(!closed){gate.reset();report(null);}});
    function frame(t,m){
      if(closed)return;
      if(t-lastSample>=480){
        lastSample=t;
        const valid=live&&!document.hidden&&!v.paused&&!v.seeking&&!v.ended&&v.readyState>=2&&v.videoWidth>0&&v.videoHeight>0;
        if(gate.sample({t,p:m.mediaTime,n:m.presentedFrames,valid})){
          emit('proof');report({...gate.result(),live,width:v.videoWidth,height:v.videoHeight,level:h.currentLevel,auto:h.autoLevelEnabled,...metrics()});
        }else if(!valid||gate.count===0)report(null);
      }
      if(!closed)cb=v.requestVideoFrameCallback(frame);
    }
    cb=v.requestVideoFrameCallback(frame);
    h.on(Hls.Events.MEDIA_ATTACHED,()=>{if(!closed)h.loadSource(source.url);});h.attachMedia(v);
    return {close};
  }catch(e){close();throw e;}
}

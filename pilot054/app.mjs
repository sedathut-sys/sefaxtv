import {Hls} from './hls.mjs';
import {captureLoop} from './capture.mjs';
import {modeAt} from './audio-mode.mjs';
const $=id=>document.getElementById(id),v=$('v');
let ready=false,started=false,stopped=false,h=null,stream=null,active=false;
let rows=[],frag=null,buffering=true,polling=false;
function paint(){
 const mode=modeAt({rows,frag,time:v.currentTime,active:active&&!stopped&&!buffering&&!v.paused&&!v.seeking&&!v.ended&&v.readyState>=2,muted:v.muted||v.volume===0});
 const el=$('audio-mode');el.dataset.mode=mode;
 el.dataset.sequence=mode==='unknown'?'':String(frag.sn);
 el.textContent=({dub:'Türkçe dublaj',original:'Orijinal yayın sesi',muted:'Ses kapalı',unknown:'Ses modu doğrulanmadı'})[mode];
}
for(const event of ['timeupdate','volumechange','pause','ended','seeking','seeked','loadeddata'])v.addEventListener(event,paint);
for(const event of ['waiting','emptied'])v.addEventListener(event,()=>{buffering=true;paint();});
v.addEventListener('stalled',()=>{if(v.readyState<2){buffering=true;paint();}});
v.addEventListener('playing',()=>{buffering=false;paint();});
function canStart(){$('capture').disabled=!ready||started||stopped||!$('consent').checked;}
$('consent').onchange=canStart;
async function tick(){
 if(stopped||polling)return;
 polling=true;
 try{
  const r=await fetch('./status.json',{cache:'no-store'});if(!r.ok)throw Error('status');
  const s=await r.json();if(stopped)return;rows=Array.isArray(s.rows)?s.rows:[];ready=s.ready;canStart();paint();
  $('status').textContent=({loading:'Modeller hazırlanıyor',ready:'Yayın sekmesini seçebilirsin',playing:'Dublaj hazırlanıyor / oynatılabilir',finished:'Oturum tamamlandı',failed:'İşlem başarısız'})[s.state]||s.state;
  $('stats').textContent='Alınan: '+s.received+' · Türkçe: '+s.totals.dub+' / '+s.totals.published+' · Orijinal: '+s.totals.original+(s.error?' · '+s.error:'');
  $('play').disabled=s.rows.length<(s.ready?3:1)||active;
 }catch{rows=[];paint();}finally{polling=false;}
}
const timer=setInterval(tick,500);tick();
$('capture').onclick=async()=>{
 if(!ready||started||stopped||!$('consent').checked)return;
 started=true;canStart();
 try{
  stream=await navigator.mediaDevices.getDisplayMedia({video:{displaySurface:'browser',width:{ideal:640},height:{ideal:360},frameRate:{ideal:25,max:25}},audio:{suppressLocalAudioPlayback:true},selfBrowserSurface:'exclude',systemAudio:'exclude',surfaceSwitching:'exclude'});
  if(stopped){stream.getTracks().forEach(t=>t.stop());return;}
  if(stream.getVideoTracks()[0]?.getSettings().displaySurface!=='browser'||!stream.getAudioTracks().length)throw Error('Yalnız sekme ve sekme sesi seçilmeli.');
  await captureLoop(stream,{stopped:()=>stopped,onClip:x=>{$('result').textContent='Kayıt parçası '+(x.index+1)+' · geçiş boşluğu '+Math.round(x.gap)+' ms';}});
  $('result').textContent='Sekme paylaşımı tamamlandı.';
 }catch(e){stream?.getTracks().forEach(t=>t.stop());$('result').textContent=String(e.message||e);await fetch('./finish',{method:'POST'}).catch(()=>{});}
};
$('play').onclick=()=>{if(active||stopped)return;if(!Hls.isSupported()){$('result').textContent='HLS desteklenmiyor';return;}active=true;frag=null;buffering=true;paint();h=new Hls({startPosition:-1,lowLatencyMode:false,maxBufferLength:20,backBufferLength:15,liveSyncDurationCount:3,liveMaxLatencyDurationCount:6});
 h.on(Hls.Events.FRAG_CHANGED,(_,d)=>{frag=d.frag;paint();});
 h.on(Hls.Events.MEDIA_ATTACHED,()=>h.loadSource('./live.m3u8'));
 h.on(Hls.Events.MANIFEST_PARSED,()=>{v.muted=false;v.play().catch(()=>{$('result').textContent='Oynatıcıdaki Play düğmesine bas';});});
 h.on(Hls.Events.ERROR,(_,d)=>{if(d.fatal){h?.destroy();h=null;active=false;frag=null;buffering=true;v.pause();paint();$('result').textContent='Oynatma hatası';}});h.attachMedia(v);};
function stop(){if(stopped)return;stopped=true;frag=null;paint();clearInterval(timer);stream?.getTracks().forEach(t=>t.stop());h?.destroy();h=null;v.pause();v.removeAttribute('src');v.load();$('capture').disabled=true;$('play').disabled=true;$('status').textContent='Durduruldu';fetch('./stop',{method:'POST',keepalive:true}).catch(()=>{});}
$('stop').onclick=stop;window.addEventListener('pagehide',stop);

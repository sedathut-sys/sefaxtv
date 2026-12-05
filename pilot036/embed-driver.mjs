// Standard provider iframe only. No video/audio extraction, API scraping, autoplay or synthetic proof.
import {CHANNELS} from './catalog.mjs';
export function embedUrl(source){
  const approved=CHANNELS.find(c=>c.id===source?.id&&c.mode==='youtube-candidate');
  if(!approved||approved.videoId!==source.videoId||approved.url!==source.url||source.dubAllowed!==false)return null;
  const url=new URL(approved.url);
  if(url.origin!=='https://www.youtube.com'||url.pathname!=='/embed/'+approved.videoId||!(/^[A-Za-z0-9_-]{11}$/).test(approved.videoId)||url.search||url.hash)return null;
  url.searchParams.set('autoplay','0');url.searchParams.set('playsinline','1');url.searchParams.set('controls','1');
  return url.href;
}
export function embedDriver(host,source,emit){
  const url=embedUrl(source);
  if(!url||host.clientWidth<200){emit('unsupported','embed-precondition');return {close(){}};}
  const frame=host.ownerDocument.createElement('iframe');
  frame.title=source.name+' — YouTube oynatıcısı';
  frame.referrerPolicy='strict-origin-when-cross-origin';
  frame.allow='encrypted-media; picture-in-picture; fullscreen';
  frame.allowFullscreen=true;
  frame.src=url;
  host.classList.add('provider-embed');
  host.append(frame);
  let closed=false;
  // No iframe load event is treated as a playback result.
  emit('manual','provider-controls');
  return {close(){if(closed)return;closed=true;frame.remove();host.classList.remove('provider-embed');}};
}

import {Controller} from './controller.mjs';
import {ChannelSwitcher} from './channel-switcher.mjs';
import {hlsDriver} from './hls-driver.mjs';
import {embedDriver} from './embed-driver.mjs';
import {CHANNELS} from './catalog.mjs';
import {mountCatalog} from './catalog-ui.mjs';
const $=id=>document.getElementById(id),host=$('host'),status=$('status'),proof=$('proof');
let catalogUI=null;
function report(r){proof.textContent=r?'Görüntü: '+r.width+' × '+r.height+' · '+(r.auto?'Otomatik kalite':'Sabit kalite')+' · Tampon: '+r.bufferSeconds.toFixed(1)+' sn'+(r.bandwidthKbps===null?'':' · Tahmini aktarım: '+r.bandwidthKbps+' kb/sn'):'';}
const show=({state,reason,attempt,source})=>{
  status.dataset.state=state;status.dataset.channel=source?.id||'';status.textContent=({idle:'Hazır',switching:'Kanal değiştiriliyor',connecting:'Bağlanıyor',ready:'Görüntü bekleniyor',playing:'Yayın oynuyor',paused:'Duraklatıldı',manual:'Oynat düğmesine bas',retrying:'Bağlantı kesildi; tekrar deneniyor ('+attempt+'/2)',exhausted:'Bağlantı kurulamadı. Tekrar başlatabilirsin.',denied:'Yayın bulunamadı veya erişim sınırlı. Otomatik deneme durdu.',unsupported:'Bu yayın veya tarayıcı desteklenmiyor'})[state]||state;
  if(source?.mode==='youtube-candidate'&&state==='manual')status.textContent='YouTube oynatıcısında Play düğmesine bas. Canlı durum ve gömme izni sağlayıcıya bağlıdır. Dublaj yok.';
  status.dataset.reason=reason;
  catalogUI?.setSelected(source?.id||null);
  const publisher=$('publisher');
  publisher.hidden=!source?.publisher;
  if(source?.publisher)publisher.href=source.publisher;else publisher.removeAttribute('href');
};
const c=new Controller({open:(s,emit)=>s.mode==='youtube-candidate'?embedDriver(host,s,emit):hlsDriver(host,report,s,emit),show});
const channels=new ChannelSwitcher({controller:c,show});
let storage;try{storage=window.localStorage;}catch{}
catalogUI=mountCatalog({root:document,channels:CHANNELS,onSelect:s=>{if(s.mode==='lab-hls'||s.mode==='youtube-candidate')channels.select(s);},onPublisher:()=>channels.stop(),storage});
$('stop').onclick=()=>channels.stop();
setInterval(()=>channels.tick(),50);
document.addEventListener('visibilitychange',()=>{if(document.hidden)channels.stop();});window.addEventListener('pagehide',()=>channels.stop());

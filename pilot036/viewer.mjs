import {Controller} from './controller.mjs';
import {hlsDriver} from './hls-driver.mjs';
const $=id=>document.getElementById(id),host=$('host'),status=$('status'),proof=$('proof');
const source=Object.freeze({name:'Bir Gün TV',url:'https://api-tv38.yayin.com.tr/birguntv/index.m3u8'});
function report(r){proof.textContent=r?'Görüntü: '+r.width+' × '+r.height+' · '+(r.auto?'Otomatik kalite':'Sabit kalite')+' · Tampon: '+r.bufferSeconds.toFixed(1)+' sn'+(r.bandwidthKbps===null?'':' · Tahmini aktarım: '+r.bandwidthKbps+' kb/sn'):'';}
const c=new Controller({open:(s,emit)=>hlsDriver(host,report,s,emit),show:({state,reason,attempt})=>{
  status.dataset.state=state;status.textContent=({idle:'Hazır',connecting:'Bağlanıyor',ready:'Görüntü bekleniyor',playing:'Yayın oynuyor',paused:'Duraklatıldı',manual:'Oynat düğmesine bas',retrying:'Bağlantı kesildi; tekrar deneniyor ('+attempt+'/2)',exhausted:'Bağlantı kurulamadı. Tekrar başlatabilirsin.',denied:'Yayın bulunamadı veya erişim sınırlı. Otomatik deneme durdu.',unsupported:'Bu yayın veya tarayıcı desteklenmiyor'})[state]||state;
  status.dataset.reason=reason;
}});
$('start').onclick=()=>c.select(source);$('stop').onclick=()=>c.stop();
setInterval(()=>c.tick(),250);
document.addEventListener('visibilitychange',()=>{if(document.hidden)c.stop();});window.addEventListener('pagehide',()=>c.stop());

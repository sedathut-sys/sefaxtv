// Bundled official publisher links; only historical Bir Gun HLS remains a separate lab source.
export const CHANNELS=Object.freeze([
  Object.freeze({"id":"birgun","name":"Bir Gün TV","category":"Haber","language":"Türkçe","mode":"lab-hls","url":"https://api-tv38.yayin.com.tr/birguntv/index.m3u8","publisher":"https://www.birguntv.com.tr/canli-tv"}),
  Object.freeze({"id":"trthaber","name":"TRT Haber","category":"Haber","language":"Türkçe","mode":"publisher","publisher":"https://www.trthaber.com/canli-yayin-izle.html"}),
  Object.freeze({"id":"aljazeera-en","name":"Al Jazeera English","category":"Haber","language":"İngilizce","mode":"publisher","publisher":"https://www.aljazeera.com/video/live"}),
  Object.freeze({"id":"euronews-en","name":"Euronews English","category":"Haber","language":"İngilizce","mode":"publisher","publisher":"https://www.euronews.com/live"}),
  Object.freeze({"id":"nasa-live","name":"NASA Live","category":"Bilim · Canlı etkinlik","language":"İngilizce","mode":"publisher","publisher":"https://www.nasa.gov/live/"}),
  Object.freeze({"id":"france24-embed","name":"France 24 English","category":"Haber","language":"İngilizce","mode":"youtube-candidate","videoId":"HvZt-nh9sGg","url":"https://www.youtube.com/embed/HvZt-nh9sGg","publisher":"https://www.youtube.com/@France24_en/live","dubAllowed":false}),
  Object.freeze({"id":"nasa-iss-embed","name":"NASA ISS — Uzay istasyonu","category":"Bilim · Canlı kamera","language":"İngilizce","mode":"youtube-candidate","videoId":"ROboUHfPUrU","url":"https://www.youtube.com/embed/ROboUHfPUrU","publisher":"https://www.nasa.gov/live/","dubAllowed":false})
]);
export const FAVORITES_KEY='sefaxtv.player039.favorites.v1';
export function normalize(value){
  return String(value).toLocaleLowerCase('tr-TR').normalize('NFD').replace(/\p{M}/gu,'').replace(/ı/g,'i').trim().replace(/\s+/g,' ');
}
export function searchChannels(channels,query,favorites,onlyFavorites=false){
  const words=normalize(query).split(' ').filter(Boolean);
  return channels.filter(c=>(!onlyFavorites||favorites.has(c.id))&&words.every(w=>normalize(c.name+' '+c.category+' '+(c.language||'')).includes(w)));
}
export function readFavorites(storage,channels){
  try{
    const raw=storage?.getItem(FAVORITES_KEY);
    if(typeof raw!=='string'||raw.length>32768)return new Set();
    const parsed=JSON.parse(raw);
    if(!Array.isArray(parsed))return new Set();
    const known=new Set(channels.map(c=>c.id));
    return new Set(parsed.filter(id=>typeof id==='string'&&known.has(id)));
  }catch{return new Set();}
}
export function writeFavorites(storage,favorites){
  try{if(!storage)return false;storage.setItem(FAVORITES_KEY,JSON.stringify([...favorites]));return true;}catch{return false;}
}

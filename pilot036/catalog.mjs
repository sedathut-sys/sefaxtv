// Bundled, reviewed sources only. Not the signed LAB catalog; no remote catalog imports.
export const CHANNELS=Object.freeze([
  Object.freeze({id:'birgun',name:'Bir Gün TV',category:'Haber',url:'https://api-tv38.yayin.com.tr/birguntv/index.m3u8',publisher:'https://www.birguntv.com.tr/canli-tv'})
]);
export const FAVORITES_KEY='sefaxtv.player039.favorites.v1';
export function normalize(value){
  return String(value).toLocaleLowerCase('tr-TR').normalize('NFD').replace(/\p{M}/gu,'').replace(/ı/g,'i').trim().replace(/\s+/g,' ');
}
export function searchChannels(channels,query,favorites,onlyFavorites=false){
  const words=normalize(query).split(' ').filter(Boolean);
  return channels.filter(c=>(!onlyFavorites||favorites.has(c.id))&&words.every(w=>normalize(c.name+' '+c.category).includes(w)));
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

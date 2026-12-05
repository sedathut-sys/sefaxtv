import assert from 'node:assert/strict';
import {CHANNELS,FAVORITES_KEY,readFavorites,searchChannels} from '../pilot036/catalog.mjs';
const official=new Map([['trthaber','https://www.trthaber.com/canli-yayin-izle.html'],['aljazeera-en','https://www.aljazeera.com/video/live'],['euronews-en','https://www.euronews.com/live'],['nasa-live','https://www.nasa.gov/live/']]);
assert.equal(CHANNELS.length,5);assert.equal(new Set(CHANNELS.map(c=>c.id)).size,5);
for(const c of CHANNELS){
  if(c.id==='birgun'){assert.equal(c.mode,'lab-hls');continue;}
  assert.equal(c.mode,'publisher');assert.equal(c.publisher,official.get(c.id));assert.equal('url' in c,false);
}
assert.deepEqual(searchChannels(CHANNELS,'ingilizce',new Set()).map(c=>c.id),['aljazeera-en','euronews-en','nasa-live']);
assert.deepEqual(searchChannels(CHANNELS,'bilim',new Set()).map(c=>c.id),['nasa-live']);
const storage={getItem:k=>{assert.equal(k,FAVORITES_KEY);return '["birgun","nasa-live","unknown"]';}};
assert.deepEqual([...readFavorites(storage,CHANNELS)],['birgun','nasa-live']);
console.log('PASS exact official links, separate lab source, no new direct stream, language search, existing favorites compatibility');

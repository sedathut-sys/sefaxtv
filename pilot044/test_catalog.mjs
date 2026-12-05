import assert from 'node:assert/strict';
import {CHANNELS,readFavorites,searchChannels} from '../pilot036/catalog.mjs';
assert.equal(CHANNELS.length,7);
assert.equal(CHANNELS.filter(x=>x.mode==='publisher').length,6);
assert.equal(CHANNELS.filter(x=>x.mode==='lab-hls').length,1);
for(const id of ['france24-embed','nasa-iss-embed']){
 const c=CHANNELS.find(x=>x.id===id);
 assert.equal(c.mode,'publisher');assert.equal(c.dubAllowed,false);assert.equal('url' in c,false);assert.equal('videoId' in c,false);
}
assert.deepEqual([...readFavorites({getItem:()=> '["birgun","nasa-live","france24-embed","nasa-iss-embed"]'},CHANNELS)],['birgun','nasa-live','france24-embed','nasa-iss-embed']);
assert.equal(searchChannels(CHANNELS,'ingilizce',new Set()).length,5);
console.log('PASS denied embeds removed, favorites IDs preserved, official links only');

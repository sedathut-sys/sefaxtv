import assert from 'node:assert/strict';
import {CHANNELS,readFavorites,searchChannels} from '../pilot036/catalog.mjs';
import {embedUrl} from '../pilot036/embed-driver.mjs';
const c=CHANNELS.filter(c=>c.mode==='youtube-candidate');
assert.equal(CHANNELS.length,7);assert.equal(new Set(CHANNELS.map(c=>c.id)).size,7);
assert.equal(c.length,1);
const france=CHANNELS.find(c=>c.id==='france24-embed');
assert.equal(france.mode,'publisher');assert.equal(france.publisher,'https://www.youtube.com/@France24_en/live');assert.equal(embedUrl(france),null);assert.equal('url' in france,false);
for(const item of c){
  assert.equal(item.dubAllowed,false);
  const u=new URL(embedUrl(item));
  assert.equal(u.origin,'https://www.youtube.com');assert.equal(u.pathname,'/embed/'+item.videoId);
  assert.equal(u.searchParams.get('autoplay'),'0');assert.equal(u.searchParams.get('controls'),'1');
  for(const changed of [{url:'https://evil.invalid/embed/'+item.videoId},{url:item.url+'?autoplay=1'},{videoId:'AAAAAAAAAAA'},{dubAllowed:true},{id:'unknown'}])assert.equal(embedUrl({...item,...changed}),null);
}
assert.equal(embedUrl(CHANNELS[0]),null);
assert.deepEqual([...readFavorites({getItem:()=> '["birgun","nasa-live","france24-embed"]'},CHANNELS)],['birgun','nasa-live','france24-embed']);
assert.equal(searchChannels(CHANNELS,'ingilizce',new Set()).length,5);
console.log('PASS allowlisted provider iframe URLs, no autoplay, no dubbing, reject altered URLs, favorites and language');

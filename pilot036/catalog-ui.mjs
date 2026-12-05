import {readFavorites,writeFavorites,searchChannels} from './catalog.mjs';
export function mountCatalog({root,channels,onSelect,onPublisher=()=>{},storage}){
  const $=id=>root.querySelector('#'+id);
  const query=$('channel-query'),only=$('only-favorites'),list=$('channel-list'),empty=$('channel-empty'),notice=$('favorite-notice');
  const doc=root.ownerDocument||root;
  let favorites=readFavorites(storage,channels),selected=null;
  function render(focusId){
    const visible=searchChannels(channels,query.value,favorites,only.checked);
    list.replaceChildren();
    empty.hidden=visible.length>0;
    empty.textContent=only.checked?'Eşleşen favori kanal yok.':'Eşleşen kanal yok.';
    let focus=null;
    for(const channel of visible){
      const row=doc.createElement('li');row.className='channel-row';
      const external=channel.mode==='publisher';
      const play=doc.createElement(external?'a':'button');
      play.className='channel-play';play.dataset.channel=channel.id;
      if(external){
        play.href=channel.publisher;play.target='_blank';play.rel='noopener noreferrer';
        play.dataset.mode='publisher';
        play.setAttribute('aria-label',channel.name+' — yayıncının sitesinde aç (yeni sekme)');
        play.addEventListener('click',()=>onPublisher(channel));
      }else{play.type='button';play.dataset.mode=channel.mode||'test';}
      const name=doc.createElement('strong');name.textContent=channel.name;
      const category=doc.createElement('small');category.textContent=channel.category+(channel.language?' · '+channel.language:'');
      play.append(name,category);
      if(external||channel.mode==='lab-hls'||channel.mode==='youtube-candidate'){
        const mode=doc.createElement('small');
        mode.textContent=external?'Yayıncının sitesinde aç ↗':channel.mode==='youtube-candidate'?'YouTube · gömme adayı · orijinal ses':'HLS laboratuvar testi';
        play.append(mode);
      }
      if(!external){
        play.setAttribute('aria-pressed',String(selected===channel.id));
        play.addEventListener('click',()=>onSelect(channel));
      }
      const fav=doc.createElement('button');fav.type='button';fav.className='channel-favorite';fav.dataset.favorite=channel.id;
      const isFavorite=favorites.has(channel.id);
      fav.textContent=isFavorite?'★':'☆';
      fav.setAttribute('aria-pressed',String(isFavorite));
      fav.setAttribute('aria-label',channel.name+(isFavorite?' favorilerden çıkar':' favorilere ekle'));
      fav.addEventListener('click',()=>{
        if(favorites.has(channel.id))favorites.delete(channel.id);else favorites.add(channel.id);
        notice.textContent=writeFavorites(storage,favorites)?'':'Favoriler yalnız bu oturumda saklanıyor.';
        render(channel.id);
      });
      if(channel.id===focusId)focus=fav;
      row.append(play,fav);
      list.append(row);
    }
    if(focusId)(focus||only).focus();
  }
  query.addEventListener('input',()=>render());
  only.addEventListener('change',()=>render());
  render();
  return {setSelected(id){selected=id;for(const button of list.querySelectorAll('button[data-channel]'))button.setAttribute('aria-pressed',String(button.dataset.channel===id));}};
}

// Only the last deliberate selection starts a connection. No prefetch or parallel players.
export class ChannelSwitcher {
  constructor({controller,show,clock=()=>performance.now(),settle=150}){
    Object.assign(this,{controller,show,clock,settle});
    this.pending=null;
  }
  select(source){
    if(!source||typeof source.id!=='string'||!source.id||typeof source.url!=='string')throw new TypeError('channel');
    const c=this.controller;
    if(this.pending?.source.id===source.id)return;
    if(!this.pending&&c.source?.id===source.id&&['connecting','ready','playing','paused','manual','retrying'].includes(c.state))return;
    const switching=!!this.pending||!!c.active||c.retryAt!==null;
    this.pending=null;c.stop();
    if(!switching){c.select(source);return;}
    this.pending={source,at:this.clock()+this.settle};
    this.show({state:'switching',source,reason:'',attempt:0});
  }
  tick(){
    if(this.pending){
      if(this.clock()<this.pending.at)return;
      const s=this.pending.source;this.pending=null;this.controller.select(s);
    }
    this.controller.tick();
  }
  stop(){this.pending=null;this.controller.stop();}
}

// Independent player controller: at most one live driver, bounded reconnects.
export class Controller {
  constructor({open,show,clock=()=>performance.now(),delays=[1500,4000],startup=22000,stall=8000}) {
    Object.assign(this,{open,show,clock,delays,startup,stall});
    this.active=null;this.source=null;this.attempts=0;this.retryAt=null;this.state='idle';
  }
  set(state,reason=''){this.state=state;this.show({state,reason,source:this.source,attempt:this.attempts});}
  close(){const old=this.active;this.active=null;old?.handle?.close();}
  stop(){this.retryAt=null;this.close();this.source=null;this.attempts=0;this.set('idle');}
  select(source){this.stop();this.source=source;this.start();}
  start(){
    this.retryAt=null;this.close();this.attempts++;
    const a={started:this.clock(),last:null,hold:false,handle:null};
    this.active=a;this.set('connecting');
    const emit=(kind,reason='')=>{
      if(this.active!==a)return;
      if(kind==='proof'){if(a.hold)return;a.last=this.clock();if(this.state!=='playing')this.set('playing');}
      else if(kind==='ready'){if(!a.hold&&a.last===null)this.set('ready');}
      else if(kind==='manual'||kind==='pause'){a.hold=true;a.last=null;this.set(kind==='pause'?'paused':'manual');}
      else if(kind==='resume'){a.hold=false;a.last=null;a.started=this.clock();this.set('ready');}
      else if(kind==='denied'||kind==='unsupported'){this.retryAt=null;this.close();this.set(kind,reason);}
      else if(kind==='error'){this.recover(reason);}
    };
    try{const h=this.open(this.source,emit);if(this.active===a)a.handle=h;else h?.close();}
    catch{if(this.active===a)this.recover('driver');}
  }
  recover(reason){
    this.close();
    const delay=this.delays[this.attempts-1];
    if(delay===undefined){this.retryAt=null;this.set('exhausted',reason);return;}
    this.retryAt=this.clock()+delay;this.set('retrying',reason);
  }
  tick(){
    const n=this.clock();
    if(this.retryAt!==null){if(n>=this.retryAt)this.start();return;}
    const a=this.active;if(!a||a.hold)return;
    if(a.last!==null&&n-a.last>=this.stall)this.recover('stall');
    else if(a.last===null&&n-a.started>=this.startup)this.recover('startup');
  }
}

// A mode label describes the selected published segment, not language recognition or audible sound.
export function modeAt({rows,frag,time,active,muted}){
 if(!active||!Number.isFinite(time)||!frag||frag.type!=='main'||!Number.isSafeInteger(frag.sn)||frag.sn<0||frag.sn>=1_000_000)return 'unknown';
 if(!Number.isFinite(frag.start)||!Number.isFinite(frag.duration)||frag.duration<=0||time<frag.start||time>=frag.start+frag.duration)return 'unknown';
 const row=rows.find(r=>r.index===frag.sn);
 if(!row||!['dub','original'].includes(row.mode))return 'unknown';
 return muted?'muted':row.mode;
}

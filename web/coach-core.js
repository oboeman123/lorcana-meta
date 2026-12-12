var CARDS,NAME2ID={},ARCH;
function canon(id,name){if(id&&CARDS[id])return id;if(id){const m=String(id).match(/^(\d+)-(?:[A-Za-z0-9]+-)?(\d+)$/);if(m&&CARDS[m[1]+'-'+m[2]])return m[1]+'-'+m[2]}
if(name){const k=NAME2ID[String(name).toLowerCase()];if(k)return k}return id||null}
const info=id=>CARDS[id]||[String(id),0,'?',0];
function findLogs(o,d=0){if(!o||d>6)return null;if(Array.isArray(o)){if(o.length>5&&o.some(e=>e&&typeof e==='object'&&/^(TURN_START|CARD_PLAYED|CARD_INKED)$/.test(e.type||'')))return o;for(const x of o){const r=findLogs(x,d+1);if(r)return r}return null}
if(typeof o==='object'){for(const k of Object.keys(o)){const r=findLogs(o[k],d+1);if(r)return r}}return null}
function classify(seen){let best=null,bs=0;const ids=[...seen];if(ids.length<3)return null;
for(const a of ARCH){let s=0;ids.forEach(id=>{if(a.cards[id])s+=1});const sc=s/ids.length;if(s>=3&&sc>bs){bs=sc;best=a}}
return best&&bs>=0.4?best.slug:null}
function parseGame(raw,meta){
 let logs=Array.isArray(raw)?raw:(raw.logs||raw.entries||raw.events||findLogs(raw));
 if(!logs||!logs.some(e=>e&&e.type))return null;
 meta=meta||{};
 const g={id:meta.gamelog_id||meta.game_id||raw.gameId||raw.game_id||raw.id||null,date:(v=>typeof v==='number'?new Date(v).toISOString():v)(meta.started_at||raw.startedAt||raw.started_at||raw.createdAt||(logs[0]&&logs[0].timestamp)||null),queue:meta.queue_id||meta.queue_name||meta.queue||raw.queue||null,
  you:+(raw.perspective||raw.viewingAs||meta.your_player||0)||null,hand:{1:[],2:[]},mull:{},seen:{1:new Set(),2:new Set()},ink:{1:0,2:0},lore:{1:0,2:0},winner:null,first:null,turns:[],conceded:null};
 if(raw.result&&raw.result.winner)g.winner=raw.result.winner;if(raw.winner&&!g.winner)g.winner=raw.winner;
 const ref=(e,k=0)=>{const r=e.cardRefs&&e.cardRefs[k];if(r)return canon(r.id||r.cardId,r.name);const d=e.data||{};if(k===0&&d.cardId)return canon(d.cardId,d.cardName);return null};
 const refList=a=>(a||[]).map(r=>r&&canon(r.id||r.cardId,r.name)).filter(Boolean);
 const hasTS=logs.some(e=>e&&e.type==='TURN_START');let cur=null,tn=0;
 const closeTurn=()=>{if(cur){cur.lore=g.lore[cur.p];cur.oLore=g.lore[cur.p===1?2:1];cur.avail=g.ink[cur.p];}};
 const startTurn=(p,ts)=>{closeTurn();tn++;cur={n:tn,p,ts0:ts||0,dur:0,inked:0,played:[],spent:0,q:0,a:0,avail:0,lore:0,oLore:0};g.turns.push(cur);if(g.first==null)g.first=p};
 for(const e of logs){if(!e||!e.type||e.undone)continue;const p=e.player,d=e.data||{};
  switch(e.type){
   case 'INITIAL_HAND':if(p){const h=e.cardRefs&&e.cardRefs.length?e.cardRefs.map((_,k)=>ref(e,k)).filter(Boolean):refList(d.initialHandCards);if(h.length)g.hand[p]=h}break;
   case 'MULLIGAN':if(p){const n=d.mulliganCount||0;let t=[];if(d.mulliganedCards)t=refList(d.mulliganedCards);else t=(e.cardRefs||[]).slice(0,n).map(r=>canon(r.id||r.cardId,r.name)).filter(Boolean);g.mull[p]={n,tossed:t}}break;
   case 'TURN_START':if(p)startTurn(p,e.timestamp);break;
   case 'TURN_END':if(cur&&cur.ts0&&e.timestamp)cur.dur=Math.round((e.timestamp-cur.ts0)/1000);break;
   case 'TURN_DRAW':if(!hasTS&&p&&(!cur||cur.p!==p||g.turns.length===0))startTurn(p,e.timestamp);break;
   case 'CARD_INKED':case 'CARD_PUT_INTO_INKWELL':if(p){g.ink[p]++;if(cur&&cur.p===p&&e.type==='CARD_INKED')cur.inked=1;const id=ref(e);if(id)g.seen[p].add(id)}break;
   case 'CARD_PLAYED':if(p){const id=ref(e);if(id)g.seen[p].add(id);if(cur&&cur.p===p&&id){const cost=d.cardCost!=null?d.cardCost:info(id)[1];const sung=!!(d.isSung||d.singerCardId);const paid=d.inkPaid!=null?d.inkPaid:(d.usedShift&&d.shiftCost!=null?d.shiftCost:cost);cur.played.push([id,cost,paid,sung?1:0]);if(!sung)cur.spent+=paid}}break;
   case 'CARD_QUEST':if(p){const id=ref(e);if(id)g.seen[p].add(id);if(cur&&cur.p===p)cur.q++;if(d.newLoreTotal!=null)g.lore[p]=d.newLoreTotal}break;
   case 'CARD_ATTACK':if(p){const id=ref(e);if(id)g.seen[p].add(id);if(cur&&cur.p===p)cur.a++}break;
   case 'LORE_GAINED':case 'LORE_LOST':if(p&&d.newLoreTotal!=null)g.lore[p]=d.newLoreTotal;break;
   case 'ABILITY_TRIGGERED':case 'ABILITY_ACTIVATED':if(p&&d.abilitySourceCardId){const id=canon(d.abilitySourceCardId,d.abilitySourceCardName);if(id)g.seen[p].add(id)}break;
   case 'GAME_CONCEDED':g.conceded=p||null;g.winner=d.winner||(p?(p===1?2:1):g.winner);break;
   case 'GAME_END':if(d.winner)g.winner=d.winner;break;
  }}
 closeTurn();
 if(!g.you){const a=g.hand[1].length,b=g.hand[2].length;g.you=a&&!b?1:b&&!a?2:1}
 const me=g.you,op=me===1?2:1;
 let win=null;if(meta.result){const r=String(meta.result).toLowerCase();win=/^w|win|won/.test(r)?true:/^l|loss|lost/.test(r)?false:null}
 if(win==null&&g.winner)win=g.winner===me;
 let myDeck=null,deckList=null;try{let dl=meta.your_decklist;if(typeof dl==='string')dl=JSON.parse(dl.replace(/'/g,'"').replace(/\bTrue\b/g,'true').replace(/\bFalse\b/g,'false').replace(/\bNone\b/g,'null'));if(Array.isArray(dl)){myDeck=new Set(dl.map(x=>canon(x.cardId,null)).filter(Boolean));deckList={};dl.forEach(x=>{const c=canon(x.cardId,null);if(c)deckList[c]=(deckList[c]||0)+(+x.count||1)})}}catch(e){}
 if(!deckList&&g.you===+raw.perspective&&Array.isArray(raw.decklist)&&raw.decklist.length){deckList={};raw.decklist.forEach(x=>{const c=canon(typeof x==='string'?x:(x&&(x.cardId||x.id)),null);if(c)deckList[c]=(deckList[c]||0)+(x&&x.count?+x.count:1)});myDeck=new Set(Object.keys(deckList))}
 const mt=g.turns.filter(t=>t.p===me);
 return{id:g.id,rid:meta.replay_id||null,gid:meta.game_id||raw.gameId||raw.game_id||null,me:(raw.playerNames&&raw.playerNames[me])||null,oppName:meta.opp_display_name||(raw.playerNames&&raw.playerNames[op])||null,reason:raw.victoryReason||meta.end_reason||null,date:g.date,queue:g.queue,opp:meta.opp_display_name||(raw.playerNames&&raw.playerNames[op])||null,first:g.first===me,win,conceded:g.conceded===me?'me':g.conceded?'opp':null,fl:[g.lore[me],g.lore[op]],
  hand:g.hand[me],mull:g.mull[me]||null,
  deck:{id:meta.your_deck_id||null,col:meta.your_deck_colors||null,list:deckList},myA:classify(myDeck||g.seen[me]),opA:classify(g.seen[op]),nTurns:mt.length,
  t:mt.slice(0,14).map(t=>({d:t.dur,k:t.n,ink:t.inked,av:t.avail,sp:t.spent,pl:t.played,q:t.q,a:t.a,lo:t.lore,ol:t.oLore})),
  seen:[...g.seen[me]],oseen:[...g.seen[op]]}}

/* ===== Review engine: checks one parsed game against the playbook ===== */
function reviewGame(g,opt){opt=opt||{};const LADs=opt.LAD||{};const arch=s=>(ARCH.find(a=>a.slug===s)||{name:'Unknown deck'}).name;
 const C=[];const add=(id,strategy,status,title,detail)=>C.push({id,strategy,status,title,detail});
 const ink=id=>!!(CARDS[id]&&CARDS[id][3]);
 // opening hand
 if(g.hand&&g.hand.length){const toss=(g.mull&&g.mull.tossed)||[];const kept=g.hand.slice();toss.forEach(id=>{const k=kept.indexOf(id);if(k>=0)kept.splice(k,1)});
  const n7=g.hand.length,put=g.mull&&g.mull.n!=null?g.mull.n:toss.length;const ki=kept.filter(ink).length,cheap=kept.filter(id=>{const c=info(id)[1];return c>=1&&c<=3}).length;
  const oi=g.hand.filter(ink).length;
  let st='good',t='Opening hand: ink and early plays looked healthy';
  const parts=[`Starting seven had ${oi} inkable card${oi===1?'':'s'}. You put back ${put} and kept ${kept.length} (${ki} inkable, ${cheap} costing 1 to 3).`];
  if(kept.length>=3&&ki<=1){st='bad';t='Opening hand: kept too few inkable cards'}
  else if(oi<=2&&put<=2){st='warn';t='Opening hand: started with 2 or fewer inkable cards and put back few'}
  else if(!kept.some(id=>{const c=info(id)[1];return c>=1&&c<=3})){st='bad';t='Opening hand: no play costing 1 to 3 in the cards you kept'}
  else if(put>=6){st='warn';t='Opening hand: you put back almost everything'}
  parts.push('Healthy range from the guides: 3 to 4 inkable cards, a play by turn 3, no hand that is only 5-cost cards. The ladder average is about 3.9 cards put back.');
  add('hand','mull-ink',st,t,parts.join(' '))}
 // inking
 const T=g.t||[];
 const miss=[];T.slice(0,5).forEach((t,i)=>{if(t.ink===0&&t.av<8)miss.push(i+1)});
 add('ink','ink-curve',miss.length?(miss.length>=2?'bad':'warn'):'good',miss.length?`Inking: skipped your ink drop on turn${miss.length>1?'s':''} ${miss.join(', ')}`:'Inking: you inked every turn through turn 5',
  miss.length?'A skipped drop is sometimes forced (no inkable card). If it was not, it cost you an ink on every later turn. Guides suggest inking roughly the first five turns, then stopping once you have enough.':'Good: steady ink through the first five turns.');
 // plays on curve
 const idle=[];[1,2,3].forEach(i=>{const t=T[i];if(t&&t.av>=i+1&&(!t.pl||t.pl.length===0))idle.push(i+1)});
 add('curve','tempo-curve',idle.length?'warn':'good',idle.length?`Tempo: no play on turn${idle.length>1?'s':''} ${idle.join(', ')} despite having ink`:'Tempo: you made a play on turns 2 to 4',idle.length?'The guides say a missed turn-2 or turn-3 play is the usual way games are lost early. Check whether the hand could not do it, or whether you held back.':'You used your early turns.');
 // ink use
 const mt=T.slice(2,7).filter(t=>t.av>=3);if(mt.length>=3){const e=mt.reduce((a,t)=>a+Math.min(1,t.sp/t.av),0)/mt.length;add('inkuse','tempo-curve',e<0.7?'warn':'good',`Ink use on turns 3 to 7: ${Math.round(100*e)}%`,e<0.7?'You left a lot of ink unspent. Songs and cost reducers lower this number, so judge it with the cards you played.':'You used most of your ink.')}
 // lore race
 const t5=T[4];if(t5){const d=t5.lo-t5.ol;add('race','lore-race',d<=-3?'bad':d<0?'warn':'good',`Lore race at your turn 5: you ${t5.lo}, opponent ${t5.ol}`,d<0?'You were behind on the clock. The tempo guide says to switch to removing their questers when behind, and to race when ahead. Ask which of those you were doing.':'You were level or ahead, which is the position to keep questing from.')}
 let key=null;for(let i=0;i<T.length;i++){const d=T[i].lo-T[i].ol;if(d<=-3&&T.slice(i).every(t=>t.lo-t.ol<=-2)){key=i+1;break}}
 if(key!=null)add('keyturn','review-why','info',`Turning point: the lore gap opened around your turn ${key}`,'From this turn on you stayed 2 or more lore behind. Look at the board and the cards in hand on this turn first.');
 // quests
 const q=T.reduce((a,t)=>a+t.q,0);if(T.length>=4)add('quest','quest-safe','info',`Quests: ${(q/T.length).toFixed(2)} per turn`,'The guides say to quest when ahead or safe, and to leave a character ready when a challenge would be a bad trade.');
 // end
 if(g.conceded==='me'){const gap=g.fl?g.fl[1]-g.fl[0]:null;add('concede','tilt',gap!=null&&gap<=3?'warn':'info',`You conceded on turn ${g.nTurns}`,gap!=null?`Final lore was ${g.fl[0]} to ${g.fl[1]}. ${gap<=3?'That was within 3 lore, so the game was still live.':''}`:'')}
 // time
 const tt=T.filter(t=>t.d>0).map(t=>t.d);if(tt.length>=4){const avg=tt.reduce((a,b)=>a+b,0)/tt.length,mx=Math.max(...tt);add('time','tilt',mx>150?'info':'good',`Time: ${Math.round(avg)} seconds per turn, slowest ${Math.round(mx)}`,'Long thinks are fine on the hardest turn. If you tend to rush after a loss, the guides recommend resetting between games.')}
 // matchup
 if(g.myA&&g.opA){const q2=(g.queue||'').toLowerCase().includes('bo1')?'bo1':'bo3';const L=LADs[q2]||LADs.bo3;if(L){const i=L.decks.findIndex(d=>d.slug===g.myA),j=L.top12.findIndex(n=>arch(g.opA)===n);if(i>=0&&j>=0&&L.mat[i][j]!=null){const w=L.mat[i][j];add('mu','mull-seat','info',`Matchup: ${arch(g.myA)} vs ${arch(g.opA)} is ${w.toFixed(0)}% on the ladder`,w<45?'An unfavourable matchup, so a loss is expected more often than not; focus on process.':w>55?'A favourable matchup, so a loss here is worth a closer look.':'A close matchup, so small decisions matter.')}}}
 const bad=C.filter(c=>c.status==='bad').length,warn=C.filter(c=>c.status==='warn').length;
 return{checks:C,key,score:{bad,warn},summary:`${bad} to fix, ${warn} to watch`}}

/* ===== Raw log store (IndexedDB): keeps compressed game logs on this device for detailed reviews ===== */
var LS=(function(){let db=null;const open=()=>db?Promise.resolve(db):new Promise((res,rej)=>{const r=indexedDB.open('lorcana-logs',1);r.onupgradeneeded=()=>r.result.createObjectStore('g');r.onsuccess=()=>{db=r.result;res(db)};r.onerror=()=>rej(r.error)});
 const tx=(m,f)=>open().then(d=>new Promise((res,rej)=>{const t=d.transaction('g',m),s=t.objectStore('g');const r=f(s);t.oncomplete=()=>res(r&&r.result);t.onerror=()=>rej(t.error)}));
 const gz=async s=>new Uint8Array(await new Response(new Blob([s]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer());
 const un=async b=>new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
 return{async put(id,raw,meta,aliases){const b=await gz(JSON.stringify(raw));const m={};['result','queue_id','queue_name','started_at','ended_at','replay_id','game_id','gamelog_id','your_player','your_decklist','opp_display_name','went_first','end_reason'].forEach(k=>{if(meta&&meta[k]!=null)m[k]=meta[k]});
   await tx('readwrite',s=>{s.put({b,meta:m},id);(aliases||[]).filter(a=>a&&a!==id).forEach(a=>s.put({alias:id},a))})},
  async get(id){let v=await tx('readonly',s=>s.get(id));if(v&&v.alias)v=await tx('readonly',s=>s.get(v.alias));if(!v||!v.b)return null;return{raw:JSON.parse(await un(v.b)),meta:v.meta||{}}},
  async del(id){await tx('readwrite',s=>{s.delete(id)})},
  async count(){return tx('readonly',s=>s.count())}}})();
if(typeof module!=='undefined')module.exports={canon,info,findLogs,classify,parseGame,reviewGame,setData:(c,a)=>{CARDS=c;ARCH=a;NAME2ID={};for(const [id,v] of Object.entries(c))NAME2ID[v[0].toLowerCase()]=id}};

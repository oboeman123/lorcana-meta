/* analyze.js: deep single-game analysis. Needs coach-core.js (canon, info, findLogs, classify, CARDS, ARCH).
   analyzeGame(raw, meta, {LAD}) -> report object, or null if the file has no game events. */
function analyzeGame(raw,meta,opt){
 meta=meta||{};opt=opt||{};const LAD=opt.LAD||{};
 const logs=(Array.isArray(raw)?raw:(raw.logs||raw.entries||raw.events||findLogs(raw))||[]).filter(e=>e&&e.type&&!e.undone);
 if(!logs.length)return null;
 const nm=id=>info(id)[0],cost=id=>info(id)[1]||0,typ=id=>info(id)[2],inkable=id=>!!info(id)[3];
 const ids=e=>{const d=e.data||{};if(e.cardRefs&&e.cardRefs.length)return e.cardRefs.map(r=>canon(r.id||r.cardId,r.name)).filter(Boolean);return d.cardId?[canon(d.cardId,d.cardName)]:[]};
 const lst=a=>(a||[]).map(r=>r&&canon(r.id||r.cardId,r.name)).filter(Boolean);
 let me=+(raw.perspective||raw.viewingAs||meta.your_player||0)||0;
 if(!me){const h=logs.filter(e=>e.type==='INITIAL_HAND'&&((e.cardRefs&&e.cardRefs.length)||(e.data&&e.data.initialHandCards&&e.data.initialHandCards.length)));me=h.length?h[0].player:1}
 const op=me===1?2:1;
 const S={lore:{1:0,2:0},ink:{1:0,2:0}};const turns=[];let cur=null,gt=0;const kk={1:0,2:0};
 let hand=[],initial=[],mull=null,oppMull=null,winner=null,reason=null,conceded=null,endLore=null,pend=null,evn=0;
 const field={1:[],2:[]};const oppSeen={},mySeen=new Set();const inkLog=[];
 const rm=id=>{const i=hand.findIndex(h=>h.id===id);if(i>=0)hand.splice(i,1)};
 const fieldRm=(p,id)=>{const i=field[p].indexOf(id);if(i>=0)field[p].splice(i,1)};
 const close=e=>{if(!cur)return;if(cur.p===me&&!cur.handStart)cur.handStart=hand.map(h=>h.id);cur.handEnd=hand.map(h=>({id:h.id,since:h.since}));cur.loreEnd={1:S.lore[1],2:S.lore[2]};cur.inkTotal=S.ink[cur.p];cur.fieldEnd=field[cur.p].slice();if(e&&e.timestamp&&cur.ts0)cur.dur=Math.round((e.timestamp-cur.ts0)/1000)};
 const start=e=>{close(null);gt++;kk[e.player]++;cur={g:gt,k:kk[e.player],p:e.player,ts0:e.timestamp||0,dur:0,ink:[],plays:[],quests:[],att:[],lost:[],drawn:[],spent:0,loreStart:{1:S.lore[1],2:S.lore[2]},fieldStart:field[e.player].slice(),handStart:null,timeLeft:null,inkAvoidable:false};turns.push(cur)};
 const snap=()=>{if(cur&&cur.p===me&&!cur.handStart)cur.handStart=hand.map(h=>h.id)};
 const see=(p,id)=>{if(!id)return;if(p===me)mySeen.add(id);else if(!(id in oppSeen))oppSeen[id]=cur?cur.g:0};
 for(const e of logs){const p=e.player,d=e.data||{};evn++;
  switch(e.type){
   case 'INITIAL_HAND':if(p===me){const h=(e.cardRefs&&e.cardRefs.length)?lst(e.cardRefs):lst(d.initialHandCards);if(h.length){initial=h.slice();hand=h.map(id=>({id,since:0}))}}break;
   case 'MULLIGAN':if(p===me){const n=d.mulliganCount||0;let toss=[],drawn=[];if(d.mulliganedCards||d.drawnCards){toss=lst(d.mulliganedCards);drawn=lst(d.drawnCards)}else if(e.cardRefs){const r=lst(e.cardRefs);toss=r.slice(0,n);drawn=r.slice(n)}
     toss.forEach(rm);drawn.forEach(id=>hand.push({id,since:0}));mull={n,toss,drawn,final:hand.map(h=>h.id)}}else if(p===op)oppMull=d.mulliganCount!=null?d.mulliganCount:null;break;
   case 'TURN_START':if(p)start(e);break;
   case 'TIMER_STARTED':if(p===me&&cur&&d.timeRemainingMs!=null)cur.timeLeft=Math.round(d.timeRemainingMs/1000);break;
   case 'CARD_DRAWN':if(p===me){const id=ids(e)[0];if(id){hand.push({id,since:cur?cur.k:0});if(cur)cur.drawn.push(id)}}break;
   case 'CARD_INKED':case 'CARD_PUT_INTO_INKWELL':{const id=ids(e)[0];S.ink[p]++;if(p===me){snap();inkLog.push({k:cur?cur.k:0,id,alts:hand.filter(h=>inkable(h.id)).map(h=>h.id)});rm(id)}if(cur&&cur.p===p&&e.type==='CARD_INKED')cur.ink.push(id);if(id)see(p,id)}break;
   case 'CARD_PLAYED':{const id=ids(e)[0];if(!id)break;if(p===me){snap();rm(id)}see(p,id);const c=d.cardCost!=null?d.cardCost:cost(id);const sung=!!(d.isSung||d.singerCardId);const paid=d.inkPaid!=null?d.inkPaid:(d.usedShift&&d.shiftCost!=null?d.shiftCost:c);
    if(cur&&cur.p===p){cur.plays.push({id,cost:c,paid,sung,shift:!!d.usedShift});if(!sung)cur.spent+=paid}if(typ(id)==='character')field[p].push(id)}break;
   case 'CARD_QUEST':{const id=ids(e)[0];see(p,id);if(cur&&cur.p===p)cur.quests.push({id,lore:d.loreGained!=null?d.loreGained:1});if(d.newLoreTotal!=null)S.lore[p]=d.newLoreTotal}break;
   case 'LORE_GAINED':case 'LORE_LOST':if(p&&d.newLoreTotal!=null)S.lore[p]=d.newLoreTotal;break;
   case 'CARD_ATTACK':{const r=ids(e),a=r[0],t=d.targetCardId?canon(d.targetCardId,d.targetCardName):r[1];see(p,a);if(p!==me)see(p,a);const at={p,id:a,tgt:t,evn,defOut:false,atkOut:false};if(cur&&cur.p===p)cur.att.push(at);pend=at}break;
   case 'CARD_DESTROYED':{const id=ids(e)[0];if(!id)break;const owner=p;const c=d.cardCost!=null?d.cardCost:cost(id);if(cur)cur.lost.push({id,owner,cost:c,zone:d.fromZone||''});
    if(typ(id)==='character')fieldRm(owner,id);if(pend&&evn-pend.evn<=10){if(id===pend.tgt&&owner!==pend.p)pend.defOut=true;if(id===pend.id&&owner===pend.p)pend.atkOut=true}}break;
   case 'CARD_RETURNED_TO_HAND':case 'CARD_RETURNED_TO_DECK':{const id=ids(e)[0];if(id){if(typ(id)==='character')fieldRm(p,id);if(p===me&&e.type==='CARD_RETURNED_TO_HAND')hand.push({id,since:cur?cur.k:0})}}break;
   case 'ABILITY_TRIGGERED':case 'ABILITY_ACTIVATED':{const id=d.abilitySourceCardId?canon(d.abilitySourceCardId,d.abilitySourceCardName):ids(e)[0];if(id)see(p,id)}break;
   case 'TURN_END':close(e);break;
   case 'GAME_CONCEDED':conceded=p||null;winner=d.winner||winner;reason='concession';break;
   case 'GAME_END':if(d.winner)winner=d.winner;if(d.victoryReason)reason=d.victoryReason;if(d.newLoreTotal!=null)endLore=d.newLoreTotal;break;
  }}
 if(cur&&!cur.loreEnd)close(null);
 if(raw.winner&&!winner)winner=raw.winner;if(raw.victoryReason&&!reason)reason=raw.victoryReason;
 let win=null;if(meta.result){const r=String(meta.result).toLowerCase();win=/^w|win|won/.test(r)?true:/^l|loss|lost/.test(r)?false:null}if(win==null&&winner)win=winner===me;
 const mine=turns.filter(t=>t.p===me),theirs=turns.filter(t=>t.p===op);if(mine.length<1)return null;
 const first=turns.length?turns[0].p===me:null;
 // decks
 let myList=null;{let dl=meta.your_decklist;if(typeof dl==='string'){try{dl=JSON.parse(dl.replace(/'/g,'"'))}catch(e){dl=null}}if(!Array.isArray(dl)&&Array.isArray(raw.decklist))dl=raw.decklist;if(Array.isArray(dl)){myList={};dl.forEach(x=>{const c=canon(typeof x==='string'?x:(x&&(x.cardId||x.id)),null);if(c)myList[c]=(myList[c]||0)+(x&&x.count?+x.count:1)})}}
 const myA=classify(myList?new Set(Object.keys(myList)):mySeen),opA=classify(new Set(Object.keys(oppSeen)));
 const aName=s=>(ARCH.find(a=>a.slug===s)||{}).name||null;
 const q=((meta.queue_id||meta.queue||'')+'').toLowerCase().includes('bo1')?'bo1':'bo3';const L=LAD[q]||LAD.bo3||null;const ladDeck=L&&myA?L.decks.find(d=>d.slug===myA):null;
 const keyNames=new Set(ladDeck?[...(first?ladDeck.play:ladDeck.draw).hand.map(x=>x[0]),...ladDeck.play.hand.map(x=>x[0])]:[]);
 // per turn derived
 const fullName=id=>nm(id);const names=a=>a.map(fullName);const cnt=a=>{const m={};a.forEach(x=>m[x]=(m[x]||0)+1);return Object.entries(m).map(([k,v])=>v>1?`${k} ×${v}`:k)};
 const bd=(a,i)=>[...new Set(a)].map(id=>fullName(id)+(typ(id)==='character'?'':''));
 mine.forEach(t=>{t.avail=t.inkTotal;t.left=Math.max(0,t.avail-t.spent);t.deficit=t.loreStart[op]-t.loreStart[me];const hs=t.handStart||[];t.inkAvoidable=t.ink.length===0&&hs.some(inkable);
  const left=t.handEnd.filter(h=>typ(h.id)!=='action'&&cost(h.id)>=1&&cost(h.id)<=t.left);t.missed=left.map(h=>h.id)});
 const F=[];const add=(kind,area,sev,turn,title,evidence,fix,strategy)=>F.push({kind,area,sev,turn,title,evidence,fix:fix||'',strategy:strategy||''});
 const T=k=>mine[k-1];
 // ===== opening
 {const final=mull?mull.final:(initial.slice());const known=!!mull||!!initial.length;
  if(known){const fi=final.filter(inkable).length,fc=final.filter(id=>cost(id)>=1&&cost(id)<=3).length,fh=final.filter(id=>cost(id)>=5).length;
   const i7=initial.filter(inkable).length,n=mull?mull.n:0,toss=mull?mull.toss:[],drawn=mull?mull.drawn:[];
   const keptIds=initial.slice();toss.forEach(id=>{const i=keptIds.indexOf(id);if(i>=0)keptIds.splice(i,1)});
   const lad=toss.filter(id=>keyNames.has(nm(id)));
   const ev=`Your seven: ${names(initial).join('; ')}. ${n?`You put back ${n}: ${names(toss).join('; ')}. You drew: ${names(drawn).join('; ')}.`:'You kept all seven.'} Final hand had ${fi} inkable card${fi===1?'':'s'}, ${fc} play${fc===1?'':'s'} costing 1 to 3 and ${fh} costing 5 or more.`;
   if(fi<=2||fc===0)add('bad','Opening hand',3,1,fi<=2?`Final hand was ink-light (${fi} inkable)`:'Final hand had no play costing 1 to 3',ev+(fi<=2?' With 2 or fewer inkable cards you are likely to miss ink drops.':' You had nothing to do on turns 1 to 3.'),n>=5?'You already put back '+n+'. Next time, look at which two or three cards actually work together on turns 1 to 3 and keep those.':'Put back expensive or uninkable cards first until you have 3 to 4 inkable cards and a play on turn 1 to 3.','mull-ink');
   else if(n>=6&&i7>=3&&initial.filter(id=>cost(id)>=1&&cost(id)<=3).length>=2)add('warn','Opening hand',2,1,`You put back ${n} of 7 from a playable hand`,ev+` The starting seven already had ${i7} inkable cards and ${initial.filter(id=>cost(id)>=1&&cost(id)<=3).length} early plays.`,'Keep a hand that already works. Fix the one or two cards that do not fit rather than redrawing nearly everything.','mull-plan');
   else add('good','Opening hand',2,1,`Opening hand: final seven had ${fi} inkable and ${fc} early plays`,ev,'','mull-ink');
   if(lad.length)add('warn','Opening hand',1,1,`You put back ${lad.length} card${lad.length>1?'s':''} the ladder rates as best openers`,`${names(lad).join('; ')} ${lad.length>1?'are':'is'} on duels.ink's list of best opening cards for ${aName(myA)||'your deck'}.`,'Check the matchup and your curve, but these cards are usually worth keeping.','mull-seat')}}
 // ===== inking
 {const miss=mine.filter(t=>t.k<=6&&t.inkAvoidable),forced=mine.filter(t=>t.k<=5&&t.ink.length===0&&!t.inkAvoidable);
  if(miss.length)add('bad','Inking',3,miss[0].k,`You skipped ${miss.length>1?miss.length+' ink drops':'an ink drop'} you could have made (turn${miss.length>1?'s':''} ${miss.map(t=>t.k).join(', ')})`,miss.map(t=>`Turn ${t.k}: ${names(t.handStart.filter(inkable)).slice(0,3).join('; ')}${t.handStart.filter(inkable).length>3?'…':''} were inkable in your hand.`).join(' '),'Each skipped drop costs one mana on every later turn. Ink every turn through turn 5 unless your hand has no inkable card.','ink-curve');
  else if(forced.length)add('info','Inking',1,forced[0].k,`You missed ink on turn${forced.length>1?'s':''} ${forced.map(t=>t.k).join(', ')} because you had no inkable card`,'That was forced by your hand, not a decision.','','ink-curve');
  else if(mine.length>=5)add('good','Inking',2,5,'You inked on every turn through turn 5','Steady ink gave you the mana to use each turn.','','ink-curve');
  // key cards inked
  const bad=inkLog.filter(x=>x.k<=6&&keyNames.has(nm(x.id)));if(bad.length)add('warn','Inking',1,bad[0].k,`You inked ${names(bad.map(x=>x.id)).slice(0,2).join(' and ')}, a card the ladder rates highly in your deck`,`On turn ${bad[0].k} you had ${bad[0].alts.length} inkable cards to choose from.`,'Ink the card you will need least. Keep cards on the deck\'s best-opener list when you have another option.','ink-curve')}
 // ===== curve / unspent mana
 {const ms=mine.filter(t=>t.missed.length&&t.left>=1&&t.k>=2);
  ms.slice(0,3).forEach(t=>add('bad','Tempo',t.k<=4?3:2,t.k,`Turn ${t.k}: ${t.left} ink unspent while holding ${names(t.missed).slice(0,2).join(' and ')}`,`You had ${t.avail} ink and spent ${t.spent}${t.plays.length?` on ${t.plays.map(p=>fullName(p.id)).join(', ')}`:' (no plays)'}. Holding: ${names(t.handEnd.map(h=>h.id)).join('; ')}.`,'Look for a play that uses all your ink, even a small one. If you were holding back on purpose, say why in your notes.','tempo-curve'));
  if(ms.length>3)add('info','Tempo',1,ms[3].k,`${ms.length-3} more turns also left castable cards in hand`,`Turns: ${ms.slice(3).map(t=>t.k).join(', ')}.`,'','tempo-curve');
  const eff=mine.filter(t=>t.k>=3&&t.k<=7&&t.avail>=3);if(eff.length>=3){const e=eff.reduce((a,t)=>a+Math.min(1,t.spent/t.avail),0)/eff.length;
   if(e>=0.85)add('good','Tempo',2,3,`You used ${Math.round(100*e)}% of your ink on turns 3 to 7`,'High mana use is the main sign of a game played on curve.','','tempo-curve');
   else if(e<0.65&&!ms.length)add('info','Tempo',1,3,`Mana use on turns 3 to 7 was ${Math.round(100*e)}%`,'Songs, shifts and cost reducers lower this number, so check whether they explain it.','','tempo-curve')}
  const e2=mine.find(t=>t.k===2),e3=mine.find(t=>t.k===3);if(e2&&e3&&e2.plays.length&&e3.plays.length&&!ms.some(t=>t.k<=3))add('good','Tempo',2,2,'You made a play on turn 2 and turn 3',`Turn 2: ${e2.plays.map(p=>fullName(p.id)).join(', ')}. Turn 3: ${e3.plays.map(p=>fullName(p.id)).join(', ')}.`,'','tempo-curve')}
 // ===== lore race
 const ser=[];turns.forEach(t=>{if(t.loreEnd)ser.push({g:t.g,p:t.p,me:t.loreEnd[me],op:t.loreEnd[op]})});
 {const eot=mine.filter(t=>t.loreEnd).map(t=>({k:t.k,d:t.loreEnd[me]-t.loreEnd[op],me:t.loreEnd[me],op:t.loreEnd[op]}));
  if(eot.length>=3){let lead=eot.filter(x=>x.d>0).length,beh=eot.filter(x=>x.d<0).length;const t5=eot[4]||eot[eot.length-1];
   let flip=null;for(let i=1;i<eot.length;i++)if((eot[i-1].d>=0&&eot[i].d<0)||(eot[i-1].d<=0&&eot[i].d>0))flip=eot[i];
   const maxDef=eot.reduce((a,x)=>x.d<a.d?x:a,eot[0]);
   if(win===false&&t5.d>=2)add('warn','The race',3,t5.k,`You led after turn ${t5.k} (you ${t5.me}, opponent ${t5.op}) and still lost`,`You led at the end of ${lead} of your ${eot.length} turns. The lead disappeared${flip?` on turn ${flip.k} (${flip.me} to ${flip.op})`:''}. ${flipCause(flip)}`,'When ahead, protect the lead: keep blockers or bounce/removal ready and avoid trades that open a hole. Ask what the opponent needed to catch up and deny it.','lore-race');
   else if(t5.d<=-3)add('bad','The race',3,t5.k,`You were behind after turn ${t5.k}: you ${t5.me}, opponent ${t5.op}`,`Your biggest deficit was ${-maxDef.d} lore after turn ${maxDef.k}. You were behind at the end of ${beh} of ${eot.length} turns.`,'When you are behind on the clock, stop racing and remove their questers, or find evasion. The race math decides which plan wins.','lore-race');
   else if(t5.d>=2&&win)add('good','The race',3,t5.k,`You led after turn ${t5.k} (you ${t5.me}, opponent ${t5.op}) and held it`,`You were ahead at the end of ${lead} of your ${eot.length} turns.`,'','lore-race');
   else if(flip&&win)add('good','The race',2,flip.k,`You came back: the race flipped on turn ${flip.k}`,`You were ${-maxDef.d} behind at worst (after turn ${maxDef.k}) and won.`,'','lore-race')}
  function flipCause(f){if(!f)return'';const t=turns.find(x=>x.p===op&&x.g===(mine.find(m=>m.k===f.k)||{g:0}).g+1)||theirs.find(x=>x.g>((mine.find(m=>m.k===f.k)||{}).g||0));if(!t)return'';const q=t.quests.reduce((a,x)=>a+x.lore,0);return `On their next turn they played ${t.plays.map(p=>fullName(p.id)).join(', ')||'nothing'} and quested for ${q}.`}
  // opponent surge
  const od=theirs.filter(t=>t.loreEnd).map(t=>({t,d:t.loreEnd[op]-t.loreStart[op]})).sort((a,b)=>b.d-a.d)[0];
  if(od&&od.d>=4)add(win===false?'bad':'info','The race',win===false?2:1,od.t.k,`Opponent gained ${od.d} lore in one turn (their turn ${od.t.k})`,`They quested with ${cnt(od.t.quests.map(x=>fullName(x.id))).join(', ')||'nothing'}${od.t.plays.length?' after playing '+od.t.plays.map(p=>fullName(p.id)).join(', '):''}.`,win===false?'A swing this big usually means several characters were free to quest. Ask whether you could have had a blocker, a challenge or a removal ready the turn before.':'','lore-race');
  // passive turns
  const pas=mine.filter(t=>t.k>=3&&t.deficit>=2&&t.fieldStart.length>=1&&t.quests.length+t.att.length===0&&t.plays.length>0);
  pas.slice(0,2).forEach(t=>add('warn','The race',2,t.k,`Turn ${t.k}: behind ${t.deficit} and no quest or challenge`,`You had ${t.fieldStart.length} character${t.fieldStart.length>1?'s':''} in play (${names(t.fieldStart).slice(0,3).join('; ')}) and only played ${t.plays.map(p=>fullName(p.id)).join(', ')}.`,'When behind, ask whether holding characters back is protecting something or just passing the race. Questing or challenging with at least some of them usually matters.','quest-safe'));
  const idle=mine.filter(t=>t.k>=3&&t.fieldStart.length>=2&&t.quests.length+t.att.length===0&&t.deficit<2&&t.plays.length>0);
  if(idle.length>=2&&win===false)add('warn','The race',1,idle[0].k,`You did not quest or challenge on ${idle.length} turns despite having characters in play`,`Turns: ${idle.map(t=>t.k).join(', ')}.`,'Questing each turn when it is safe is how the race is won.','quest-safe')}
 // ===== challenges & banishes
 {const A=mine.flatMap(t=>t.att.map(a=>({...a,k:t.k})));const done=A.filter(a=>a.tgt);
  const res=a=>a.defOut&&a.atkOut?'traded':a.defOut?'won':a.atkOut?'lost':'bounced';
  const text=a=>`Turn ${a.k}: ${fullName(a.id)} (cost ${cost(a.id)}) challenged ${fullName(a.tgt)} (cost ${cost(a.tgt)}): ${res(a)==='won'?'their character was banished':res(a)==='lost'?'yours was banished':res(a)==='traded'?'both banished':'neither banished'}`;
  const lost=done.filter(a=>res(a)==='lost'),bt=done.filter(a=>res(a)==='traded'&&cost(a.id)>cost(a.tgt)+1),won=done.filter(a=>res(a)==='won'&&cost(a.tgt)>=cost(a.id));
  if(lost.length||bt.length)add('bad','Combat',2,(lost[0]||bt[0]).k,`${lost.length+bt.length} poor challenge${lost.length+bt.length>1?'s':''}`,[...lost,...bt].slice(0,3).map(text).join('. ')+'.','Before challenging, check strength and damage on both sides and whether the trade costs you more than it removes. If it does not clearly help the race, quest instead.','lore-race');
  if(won.length)add('good','Combat',2,won[0].k,`${won.length} good challenge${won.length>1?'s':''}`,won.slice(0,3).map(text).join('. ')+'.','','lore-race');
  const myLost=mine.concat(theirs).flatMap(t=>t.lost).filter(x=>x.owner===me),opLost=turns.flatMap(t=>t.lost).filter(x=>x.owner===op);
  const mc=myLost.reduce((a,x)=>a+x.cost,0),oc=opLost.reduce((a,x)=>a+x.cost,0);
  if(myLost.length+opLost.length>=3){const diff=oc-mc;add(diff<=-6&&win===false?'warn':diff>=6&&win!==false?'good':'info','Combat',diff<=-6&&win===false?2:1,0,`Banished: you lost ${myLost.length} card${myLost.length===1?'':'s'} (${mc} ink worth), they lost ${opLost.length} (${oc})`,diff<=-6?'You gave up more material than you took.':diff>=6?'You traded up.':'Roughly even trades.',diff<=-6&&win===false?'Look for the trades that cost you the most and whether quest-and-protect would have been better.':'','lore-race')}}
 // ===== stranded cards
 {const lastT=mine[mine.length-1];const held=lastT.handEnd.map(h=>({id:h.id,n:lastT.k-h.since})).filter(h=>h.n>=4&&typ(h.id)!=='action');
  if(held.length&&win===false)add('warn','Card use',1,lastT.k,`${held.length} card${held.length>1?'s':''} stuck in hand for 4+ turns`,held.slice(0,3).map(h=>`${fullName(h.id)} (cost ${cost(h.id)}) for ${h.n} turns`).join('; ')+'.',`If a card is not going to be cast soon, ${held.some(h=>inkable(h.id))?'it may be better as ink earlier, and ':''}the deck might want a different curve.`,'tempo-curve')}
 // ===== time
 {const tl=mine.filter(t=>t.timeLeft!=null).map(t=>t.timeLeft);if(tl.length>=3){const mn=Math.min(...tl);const lowT=mine.find(t=>t.timeLeft===mn);
   if(mn<45)add('warn','Time',2,lowT.k,`Your clock fell to ${Math.floor(mn/60)}:${String(mn%60).padStart(2,'0')} on turn ${lowT.k}`,'Time pressure makes you skip checks. The timer starts each turn from what you had left, plus a bonus.','Spend extra time only on the one or two pivotal turns and play the obvious turns fast.','one-focus');
   const long=mine.filter(t=>t.dur>=120);if(long.length)add('info','Time',1,long[0].k,`${long.length} long turn${long.length>1?'s':''} (2 minutes or more)`,long.map(t=>`Turn ${t.k}: ${Math.floor(t.dur/60)}:${String(t.dur%60).padStart(2,'0')}`).join(', ')+'. Check that the time went to the hardest decisions.','','one-focus')}}
 // ===== ending
 {const lastL=ser.length?ser[ser.length-1]:null;const fm=endLore!=null&&win?endLore:(lastL?lastL.me:0);
  if(conceded===me&&reason==='concession'){const l=lastL;const gap=l?l.op-l.me:null;add(gap!=null&&gap<=4&&(l.op<15)?'warn':'info','Ending',gap!=null&&gap<=4?2:1,mine.length,`You conceded on turn ${mine.length}`,l?`Lore was ${l.me} (you) to ${l.op}.`:'',gap!=null&&gap<=4?'The game was still live. Conceding gives up the chance of a topdeck or an opponent misplay.':'If the game was out of reach, conceding saves time.','tilt')}
  else if(conceded===op)add('good','Ending',1,mine.length,'Your opponent conceded',`Final lore was ${lastL?lastL.me+' to '+lastL.op:'unknown'}. Pressure you applied forced it.`,'','lore-race');
  if(win===false&&!conceded){const o15=theirs.find(t=>t.loreEnd&&t.loreEnd[op]>=15);if(o15){const m=mine.find(t=>t.g>o15.g&&t.loreEnd)||null;add('info','Ending',1,o15.k,`Opponent crossed 15 lore on their turn ${o15.k}`,`You were at ${o15.loreEnd[me]}. From here you needed to either race or stop their questers; check what you did on your next turn.`,'','lore-race')}}}
 // ===== opponent & context
 const oppKey=Object.entries(oppSeen).sort((a,b)=>a[1]-b[1]).map(([id,g])=>({id,turn:Math.ceil(g/2)}));
 const opp={name:meta.opp_display_name||(raw.playerNames&&raw.playerNames[op])||null,deck:aName(opA),mull:oppMull,cards:oppKey.slice(0,14).map(x=>({name:nm(x.id),cost:cost(x.id),turn:x.turn})),
  curve:theirs.map(t=>({k:t.k,ink:t.inkTotal,plays:t.plays.map(p=>p.cost),lore:t.loreEnd?t.loreEnd[op]:null}))};
 if(oppMull!=null&&oppMull>=4)add('info','Opponent',1,1,`The opponent put back ${oppMull} cards`,win===false?'They still won, so their redrawn hand was good. That is variance, not something you did.':'A heavy mulligan from them helped your game.','','review-why');
 {const exp=[],n=Math.min(mine.length,4);const seenIds=[...(mull?mull.final:initial)];mine.slice(0,n).forEach(t=>t.drawn.forEach(id=>seenIds.push(id)));const ni=seenIds.filter(inkable).length;
  let frac=0.8;if(myList){let tot=0,ink=0;Object.entries(myList).forEach(([id,c])=>{tot+=c;if(inkable(id))ink+=c});if(tot)frac=ink/tot}const ex=seenIds.length*frac;
  if(seenIds.length>=10&&ni<=ex-2)add('info','Variance',1,0,`Ink-light draws: ${ni} inkable among your first ${seenIds.length} cards (expected about ${ex.toFixed(1)})`,'Some of a loss here is simply the draw.','','review-why');
  if(seenIds.length>=10&&ni>=ex+2)add('info','Variance',1,0,`Ink-rich draws: ${ni} inkable among your first ${seenIds.length} cards (expected about ${ex.toFixed(1)})`,'A little help from the draw.','','review-why')}
 let ladWR=null;if(L&&myA&&opA){const i=L.decks.findIndex(d=>d.slug===myA),j=L.top12.findIndex(n=>n===aName(opA));if(i>=0&&j>=0&&L.mat[i][j]!=null)ladWR=L.mat[i][j]}
 // ===== score
 const sv=(k)=>F.filter(f=>f.kind===k).reduce((a,f)=>a+f.sev,0);
 const score=Math.max(0,Math.min(100,Math.round(100-9*sv('bad')-4*sv('warn')+2*F.filter(f=>f.kind==='good').length)));
 const grade=score>=85?'A':score>=70?'B':score>=55?'C':'D';
 const poor=F.filter(f=>f.kind==='bad'||f.kind==='warn').sort((a,b)=>(b.kind==='bad')-(a.kind==='bad')||b.sev-a.sev||a.turn-b.turn);
 const goodL=F.filter(f=>f.kind==='good').sort((a,b)=>b.sev-a.sev||a.turn-b.turn);
 const good=score>=70;let quad;
 if(win===true&&good)quad='Good process, good result: repeat this.';else if(win===true)quad='You won, but the process had real problems. That is a lucky win, so fix them before they cost you a game.';else if(win===false&&good)quad='Good process, bad result: mostly variance or matchup. Do not change what worked.';else if(win===false)quad='Process problems and a loss: the fixes below are where the games come from.';else quad='Result unknown.';
 // timeline rounds
 const rounds=turns.map(t=>{const own=t.p===me;const lore=t.loreEnd?`${t.loreEnd[me]}-${t.loreEnd[op]}`:'';const ln=[];
  if(t.ink.length)ln.push('Inked '+(own?names(t.ink).join(', '):(t.ink.length+' card'+(t.ink.length>1?'s':''))));
  if(t.plays.length)ln.push('Played '+t.plays.map(p=>`${fullName(p.id)} (${p.sung?'sung':p.paid})`).join(', '));
  if(t.quests.length)ln.push(`Quested with ${cnt(t.quests.map(x=>fullName(x.id))).join(', ')} for ${t.quests.reduce((a,x)=>a+x.lore,0)}`);
  t.att.forEach(a=>ln.push(`Challenged ${a.tgt?fullName(a.tgt):'a character'} with ${fullName(a.id)}${a.defOut&&a.atkOut?' (both banished)':a.defOut?' (banished it)':a.atkOut?' (was banished)':''}`));
  const lostO=t.lost.filter(x=>x.owner!==t.p).map(x=>fullName(x.id)),lostM=t.lost.filter(x=>x.owner===t.p).map(x=>fullName(x.id));if(lostM.length)ln.push('Lost '+lostM.join(', '));if(lostO.length)ln.push('Banished '+lostO.join(', '));
  const fl=F.filter(f=>f.turn===t.k&&((own&&true)||false)&&f.kind!=='info'&&own).map(f=>f.kind);
  return{g:t.g,k:t.k,own,lore,avail:t.inkTotal,spent:t.spent,lines:ln,dur:t.dur,flags:own?F.filter(f=>f.turn===t.k&&(f.kind==='bad'||f.kind==='warn')).length?'bad':F.filter(f=>f.turn===t.k&&f.kind==='good').length?'good':'':''}});
 return{meta:{me:(raw.playerNames&&raw.playerNames[me])||meta.my_display_name||null,date:(v=>typeof v==='number'?new Date(v).toISOString():v)(meta.started_at||raw.createdAt||(logs[0]&&logs[0].timestamp)||null),queue:meta.queue_id||meta.queue||null,id:raw.gameId||meta.game_id||meta.gamelog_id||null,rid:meta.replay_id||null,win,first,turns:mine.length,reason,conceded:conceded===me?'me':conceded?'opp':null,finalLore:ser.length?[ser[ser.length-1].me,ser[ser.length-1].op]:[0,0],concededBy:conceded},
  myDeck:{arch:aName(myA),slug:myA,list:myList},opp,ladWR,mull:mull?{n:mull.n,toss:names(mull.toss),drawn:names(mull.drawn),final:names(mull.final)}:null,initial:names(initial),series:ser,
  findings:F,good:goodL,poor,score,grade,quad,rounds,inkLog:inkLog.map(x=>({k:x.k,card:fullName(x.id)})),
  plan:poor.slice(0,3).map(f=>({title:f.title,fix:f.fix,strategy:f.strategy,question:f.turn?`On turn ${f.turn}, what else could you have done, and what did you expect to happen?`:'What would you do differently with the same hand?'}))}}
if(typeof module!=='undefined'){module.exports.analyzeGame=analyzeGame}

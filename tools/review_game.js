#!/usr/bin/env node
// Review one duels.ink game against the playbook and write a journal entry you can import.
// Usage: node tools/review_game.js <replay link | replay id | .replay.gz/.json file> [--out entry.json]
// Replay links (https://duels.ink/r/<id>) are public; no token is needed.
const fs=require('fs'),vm=require('vm'),zlib=require('zlib'),path=require('path'),cp=require('child_process');
const root=path.join(__dirname,'..'),site=fs.existsSync(path.join(root,'site/data'))?path.join(root,'site'):root;
const arg=process.argv[2];const oi=process.argv.indexOf('--out');const out=oi>0?process.argv[oi+1]:'journal-entry.json';
if(!arg){console.error('Usage: node tools/review_game.js <replay link|id|file> [--out file]');process.exit(1)}
let buf,url='';
if(fs.existsSync(arg))buf=fs.readFileSync(arg);else{const m=arg.match(/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i);if(!m){console.error('Could not find a game id in that link.');process.exit(1)}
 url='https://duels.ink/r/'+m[0];buf=cp.execFileSync('curl',['-sSL','--fail','--max-time','60',url],{maxBuffer:1<<28})}
if(buf[0]===0x1f&&buf[1]===0x8b)buf=zlib.gunzipSync(buf);
const raw=JSON.parse(buf.toString('utf8'));
const ctx={console,module:{exports:{}}};vm.createContext(ctx);vm.runInContext(fs.readFileSync(path.join(root,'web/coach-core.js'),'utf8'),ctx);vm.runInContext(fs.readFileSync(path.join(root,'web/analyze.js'),'utf8'),ctx);const M=ctx.module.exports;
const rd=f=>JSON.parse(fs.readFileSync(path.join(site,'data',f),'utf8'));
M.setData(rd('cards.json'),rd('archetypes.json'));const LAD={bo1:rd('bo1.json'),bo3:rd('bo3.json')};
const A=vm.runInContext('analyzeGame',ctx)(raw,{replay_id:url?url.split('/').pop():null},{LAD});if(!A){console.error('No game events in that file.');process.exit(1)}
const m=A.meta;console.log(`${m.win==null?'?':m.win?'WIN':'LOSS'} · ${m.first?'on the play':'on the draw'} · ${m.turns} turns · ${m.finalLore[0]}-${m.finalLore[1]} · grade ${A.grade} (${A.score})\n${A.myDeck.arch||'?'} vs ${A.opp.deck||'?'}\n${A.quad}\n`);
console.log('WHAT WENT WELL');A.good.forEach(f=>console.log(`  + ${f.title}\n      ${f.evidence}`));
console.log('\nWHAT WENT POORLY');A.poor.forEach(f=>console.log(`  - ${f.title}\n      ${f.evidence}\n      Fix: ${f.fix}`));
console.log('\nHOW TO IMPROVE');A.plan.forEach((x,i)=>console.log(`  ${i+1}. ${x.title}\n     ${x.fix}\n     ${x.question}`));
console.log('\nTURN BY TURN');A.rounds.forEach(r=>console.log(`  ${r.own?'You':'Opp'} T${r.k} [${r.lore}] ${r.lines.join('; ')}`));
const now=new Date().toISOString();const tags=[...new Set(A.poor.map(f=>f.strategy).filter(Boolean))];
const e={id:'d:'+(m.id||Date.now()),kind:'duels',source:'replay-review',date:m.date||now,url,event:'duels.ink',format:'duels.ink',myDeck:A.myDeck.arch||'',oppDeck:A.opp.deck||'',result:m.win==null?'':m.win?'W':'L',first:m.first,turns:m.turns,rating:'',
 notes:{turning:A.poor[0]&&A.poor[0].turn?`Turn ${A.poor[0].turn}: ${A.poor[0].title}.`:'',unexpected:'',next:A.plan[0]?A.plan[0].fix:'',state:'calm'},tags,checks:A.findings.filter(f=>f.kind!=='info').map(f=>({id:f.area,strategy:f.strategy,status:f.kind,title:f.title})),lore:m.finalLore,
 analysis:{grade:A.grade,score:A.score,quad:A.quad,good:A.good.slice(0,6).map(f=>({title:f.title,evidence:f.evidence})),poor:A.poor.slice(0,8).map(f=>({title:f.title,evidence:f.evidence,fix:f.fix,strategy:f.strategy})),plan:A.plan,series:A.series.map(x=>[x.me,x.op])},createdAt:now,updatedAt:now};
fs.writeFileSync(out,JSON.stringify({format:'lorcana-journal-v1',exportedAt:now,entries:[e]},null,1));console.log(`\nWrote ${out}. Import it on the Journal page > Backup.`);

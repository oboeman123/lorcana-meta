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
const ctx={console,module:{exports:{}}};vm.createContext(ctx);vm.runInContext(fs.readFileSync(path.join(root,'web/coach-core.js'),'utf8'),ctx);const M=ctx.module.exports;
const rd=f=>JSON.parse(fs.readFileSync(path.join(site,'data',f),'utf8'));
M.setData(rd('cards.json'),rd('archetypes.json'));const LAD={bo1:rd('bo1.json'),bo3:rd('bo3.json')};
const g=M.parseGame(raw,{replay_id:url?url.split('/').pop():null});if(!g){console.error('No game events in that file.');process.exit(1)}
const R=M.reviewGame(g,{LAD});const nm=s=>{const a=(JSON.parse(fs.readFileSync(path.join(site,'data/archetypes.json')))).find(x=>x.slug===s);return a?a.name:''};
console.log(`${g.win==null?'?':g.win?'WIN':'LOSS'} · ${g.first?'on the play':'on the draw'} · ${g.nTurns} turns · ${g.me||''} vs ${g.oppName||''} · ${g.reason||''}\n${R.summary}\n`);
R.checks.forEach(c=>console.log(`[${c.status.toUpperCase()}] ${c.title}\n    ${c.detail}`));
const now=new Date().toISOString();const tags=[...new Set(R.checks.filter(c=>c.status==='bad'||c.status==='warn').map(c=>c.strategy))];
const e={id:'d:'+(g.gid||g.id||Date.now()),kind:'duels',source:'replay-review',date:g.date||now,url,event:'duels.ink',format:'duels.ink',myDeck:nm(g.myA),oppDeck:nm(g.opA),result:g.win==null?'':g.win?'W':'L',first:g.first,turns:g.nTurns,rating:'',
 notes:{turning:R.key?`Gap opened around my turn ${R.key}.`:'',unexpected:'',next:'',state:'calm'},tags,checks:R.checks.map(c=>({id:c.id,strategy:c.strategy,status:c.status,title:c.title})),hand:g.mull?{put:g.mull.n}:null,lore:g.fl,createdAt:now,updatedAt:now};
fs.writeFileSync(out,JSON.stringify({format:'lorcana-journal-v1',exportedAt:now,entries:[e]},null,1));console.log(`\nWrote ${out}. Import it on the Journal page > Backup.`);

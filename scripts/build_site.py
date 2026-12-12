"""Assemble the static site. Usage: build_site.py SITE_DIR  (cwd=work; scripts in ../scripts)"""
import sys,shutil,os,json,datetime
site=sys.argv[1];web=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','web')
os.makedirs(site+'/img',exist_ok=True);os.makedirs(site+'/pdf',exist_ok=True);os.makedirs(site+'/data',exist_ok=True)
for q in ('bo1','bo3'):
    shutil.copy(f'slides_{q}.html',f'{site}/slides-{q}.html')
    for src,dst in ((f'info_{q}.html',f'overview-{q}.html'),(f'notes_{q}.html',f'notes-{q}.html')):
        h=open(src).read()
        bar='<div id="rbar" style="position:fixed;top:0;left:0;right:0;z-index:99;display:flex;gap:4px;flex-wrap:nowrap;overflow-x:auto;align-items:center;background:#0a0f1f;border-bottom:1px solid #25305c;padding:8px 14px;font:600 14px -apple-system,Segoe UI,sans-serif;white-space:nowrap"><a href="index.html" style="color:#f2c14e;text-decoration:none;font-weight:800;margin-right:10px">◆ Glimmer Lab</a><a href="planner.html" style="color:#98a2c8;text-decoration:none;padding:5px 9px">Planner</a><a href="replays.html" style="color:#98a2c8;text-decoration:none;padding:5px 9px">Replay coach</a><a href="overview-bo1.html" style="color:#98a2c8;text-decoration:none;padding:5px 9px">BO1</a><a href="overview-bo3.html" style="color:#98a2c8;text-decoration:none;padding:5px 9px">BO3</a><a href="notes-bo1.html" style="color:#98a2c8;text-decoration:none;padding:5px 9px">BO1 notes</a><a href="notes-bo3.html" style="color:#98a2c8;text-decoration:none;padding:5px 9px">BO3 notes</a><span style="margin-left:auto"></span>'+('<span style="color:#98a2c8;margin-right:4px">Decklists:</span><button id="vt-t" style="background:#18224a;color:#eaedf9;border:1px solid #25305c;border-radius:8px;padding:4px 10px;font:700 13px sans-serif;cursor:pointer">Text</button><button id="vt-v" style="background:#18224a;color:#eaedf9;border:1px solid #25305c;border-radius:8px;padding:4px 10px;font:700 13px sans-serif;cursor:pointer;margin:0 10px 0 4px">Visual</button>' if dst.startswith('notes') else '')+'<a href="pdf/core-%s-notes.pdf" style="color:#1a1200;background:#f2c14e;text-decoration:none;padding:5px 12px;border-radius:8px">PDF</a></div>'%q
        if dst.startswith('notes'):h=h.replace('</head>','<style>@media screen{body{max-width:980px;margin:0 auto!important;padding:20px 26px 60px!important}section{margin-bottom:40px}}</style></head>',1)
        h=h.replace('</head>','<style>@media print{#rbar,#rsp{display:none!important}}</style></head>',1)
        h=h.replace('<body>','<body>'+bar+'<div id="rsp" style="height:46px"></div>',1)
        if dst.startswith('notes'):
            h=h.replace('</body>','<script>(function(){var b=document.body;function set(x){b.classList.toggle("vm",x);localStorage.setItem("declview",x?"v":"t")}set(localStorage.getItem("declview")==="v");document.getElementById("vt-t").onclick=function(){set(false)};document.getElementById("vt-v").onclick=function(){set(true);var d=document.querySelector(".decks");if(d)d.scrollIntoView()}})()</script></body>')
        if dst.startswith('overview'):
            h=h.replace('</body>','<script>(function(){var w=document.documentElement.clientWidth,t=1580;if(w<t){var z=document.createElement("div");z.style.zoom=(w/t).toFixed(3);z.style.width="1500px";z.style.padding="36px 40px";document.body.style.width="auto";document.body.style.padding="0";document.body.style.overflowX="hidden";var sp=document.getElementById("rsp");while(sp.nextSibling)z.appendChild(sp.nextSibling);document.body.appendChild(z)}})()</script></body>')
        open(f'{site}/{dst}','w').write(h)
    shutil.copy(f'data_{q}.json',f'{site}/data/{q}.json')
shutil.copy(web+'/style.css',site+'/style.css')
for f in ('jszip.min.js','ui.js'):shutil.copy(web+'/'+f,site+'/'+f)
shutil.copy(os.path.join(web,'..','tools','download_my_games.py'),site+'/download_my_games.py')
shutil.copy(os.path.join(web,'..','data','tournament_old.json'),site+'/data/tournament_old.json')
shutil.copy(os.path.join(web,'..','data','playbook.json'),site+'/data/playbook.json')
try:
    _e=json.load(open('m_bo3.json'))['meta']['eras'];json.dump([{'name':x['name'],'start':x['startedAt'][:10],'end':(x.get('endedAt') or '')[:10]} for x in [_e['currentEra']]+_e['pastEras']],open(site+'/data/eras.json','w'))
except Exception as _x:print('eras skipped',_x)
shutil.copy(os.path.join(web,'coach-core.js'),site+'/coach-core.js')
shutil.copy(os.path.join(web,'analyze.js'),site+'/analyze.js')
shutil.copy(os.path.join(web,'..','data','inkdecks_tier.json'),site+'/data/inkdecks_tier.json')
shutil.copy(os.path.join(web,'..','data','worlds2026.json'),site+'/data/worlds2026.json')
if os.path.exists('cardimg.json'):shutil.copy('cardimg.json',site+'/data/cardimg.json')
if os.path.exists('cardart.json'):shutil.copy('cardart.json',site+'/data/cardart.json')
import re
txt=open('cards.js',encoding='utf8',errors='ignore').read()
cards={}
for m in re.finditer(r'\{"id":"(\d+-\d+)","fullId":"[^"]*","sortNumber":\d+,"name":"((?:[^"\\]|\\.)*)",(?:"title":"((?:[^"\\]|\\.)*)",)?"(?:fullName":"[^"]*","slug":"[^"]*",")?(?:slug":"[^"]*",")?type":"(\w+)","colors":\[[^\]]*\],"cost":(\d+),"inkable":(true|false)',txt):
    nm=m.group(2).replace('\\"','"');t=(m.group(3) or '').replace('\\"','"')
    cards[m.group(1)]=[nm+(' - '+t if t else ''),int(m.group(5)),m.group(4),1 if m.group(6)=='true' else 0]
json.dump(cards,open(site+'/data/cards.json','w'),separators=(',',':'))
arch=[]
import glob
for q in ('bo1','bo3'):pass
m1=json.load(open('m_bo1.json'));slug2n={}
dd=json.load(open('data_bo1.json'))
for x in dd['decks']:slug2n[x['slug']]=x['n']
byslug={}
for pr in m1['profiles']:
    sl=pr['archetypeSlug']
    if sl not in byslug or pr['sampleCount']>byslug[sl]['sampleCount']:byslug[sl]=pr
gm={}
for pr in m1['profiles']:gm[pr['archetypeSlug']]=gm.get(pr['archetypeSlug'],0)+pr['gamesPlayed']
for sl,_ in sorted(gm.items(),key=lambda t:-t[1])[:14]:
    pr=byslug[sl];arch.append(dict(slug=sl,name=slug2n.get(sl,'/'.join(c.capitalize() for c in pr['colors'])+' '+str(pr.get('archetypeName') or '')),colors=pr['colors'],cards=pr['centroidCounts']))
json.dump(arch,open(site+'/data/archetypes.json','w'),separators=(',',':'))
print('cards',len(cards),'arch',len(arch))
wj=json.load(open('weeks.json'))
nav=open(web+'/nav.html').read()
def page(title,body,fn):
    open(f'{site}/{fn}','w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0a0f1f"><title>{title} · Glimmer Lab</title><link rel="stylesheet" href="style.css"></head><body>{nav}<main class="w page">{body}</main><footer class="f w">Updated {wj["fetched"]} (nightly) · Data: duels.ink, weeks {wj["pair"][0]} and {wj["pair"][1]} · All ranks</footer><script src="ui.js"></script></body></html>')
idx=open(web+'/index_body.html').read().replace('{{DATE}}',wj['fetched']).replace('{{W1}}',wj['pair'][0]).replace('{{W2}}',wj['pair'][1])
d=json.load(open('data_bo1.json'));d3=json.load(open('data_bo3.json'))
def top(dd):
    R=sorted(dd['decks'],key=lambda x:-x['ev']);return ' &gt; '.join(f'{x["n"]} ({x["ev"]:.1f})' for x in R[:4])
def seat(x,k):
    n=w=0
    for m in x['mu']:
        if m.get('mirror') or m.get(k) is None:continue
        n+=m['share']*m[k];w+=m['share']
    return n/w if w else None
def rk(dd,key='ev'):
    for x in dd['decks']:
        x['evp']=seat(x,'otp');x['evd']=seat(x,'otd');x['floor']=min(x['evp'],x['evd'])
    f={'ev':'ev','d':'evd','f':'floor'}[key]
    R=sorted(dd['decks'],key=lambda x:-x[f])[:6];lo=min(x[f] for x in R)-1.5;hi=max(x[f] for x in R)
    INK={'amber':'#f2b134','amethyst':'#9b6bd1','emerald':'#2fa86a','ruby':'#d8434f','sapphire':'#3f86d6','steel':'#8a96a3'}
    h=''
    for i,x in enumerate(R,1):
        dots=''.join(f'<i style="background:{INK.get(c,"#888")}"></i>' for c in x['colors'])
        h+=f'<div class="n">{i}</div><div class="nm"><span class="dots">{dots}</span><b>{x["n"]}</b></div><div class="v">{x[f]:.1f}%</div><div class="seat"><div class="bar2"><i style="width:{100*(x[f]-lo)/(hi-lo):.0f}%"></i></div><small>OTP {x["evp"]:.1f} · OTD {x["evd"]:.1f}</small></div>'
    return h
def easy(dd):
    for x in dd['decks']:
        x['evp']=seat(x,'otp');x['evd']=seat(x,'otd')
    a=max(dd['decks'],key=lambda x:x['ev']);z=max(dd['decks'],key=lambda x:x['evd'])
    t=f'<b>Easy pick: {a["n"]}.</b> It wins the most against what people are playing right now.'
    if z['n']==a['n']:t+=' It also holds up best on the draw (OTD).'
    else:t+=f' If you are worried about going second, <b>{z["n"]}</b> holds up best on the draw (OTD).'
    return t
idx=idx.replace('{{EASY}}',easy(d3))
idx=idx.replace('{{RANK1}}',rk(d)).replace('{{RANK3}}',rk(d3)).replace('{{RANK1D}}',rk(d,'d')).replace('{{RANK3D}}',rk(d3,'d')).replace('{{TOP1N}}',sorted(d['decks'],key=lambda x:-x['ev'])[0]['n']).replace('{{TOP3N}}',sorted(d3['decks'],key=lambda x:-x['ev'])[0]['n'])
page('Lorcana Core – Tournament Prep',idx,'index.html')
page('Community trends',open(f'{site}/trends_body.html').read(),'trends.html')
page('History','<h1>History</h1><p class="lead">Daily snapshots of each deck\'s expected win rate and share. Lines fill in as nights accumulate.</p>'+open(f'{site}/history_body.html').read(),'history.html')
page('What changed','<h1>What changed</h1><p class="lead">Movers since yesterday and since last week.</p>'+open(f'{site}/changes_body.html').read(),'changes.html')
page('Matchup planner',open(web+'/planner_body.html').read(),'planner.html')
page('Mulligan trainer',open(web+'/mulligan_body.html').read(),'mulligan.html')
page('Match-day card',open(web+'/matchday_body.html').read(),'matchday.html')
page('Compare decks',open(web+'/compare_body.html').read(),'compare.html')
page('Game journal',open(web+'/journal_body.html').read(),'journal.html')
page('Playbook',open(web+'/playbook_body.html').read(),'playbook.html')
page('Replay coach',open(web+'/replays_body.html').read(),'replays.html')
page('Tournament mode',open(web+'/tournament_body.html').read(),'tournament.html')
for f in ('trends_body.html','history_body.html','changes_body.html'):os.remove(f'{site}/{f}')
open(site+'/.nojekyll','w').write('')

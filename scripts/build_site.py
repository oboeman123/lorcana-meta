"""Assemble the static site. Usage: build_site.py SITE_DIR  (cwd=work; scripts in ../scripts)"""
import sys,shutil,os,json,datetime
site=sys.argv[1];web=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','web')
os.makedirs(site+'/img',exist_ok=True);os.makedirs(site+'/pdf',exist_ok=True);os.makedirs(site+'/data',exist_ok=True)
for q in ('bo1','bo3'):
    for src,dst in ((f'info_{q}.html',f'overview-{q}.html'),(f'notes_{q}.html',f'notes-{q}.html')):
        h=open(src).read()
        h=h.replace('<body>','<body><div style="position:fixed;top:6px;left:6px;z-index:9;font:13px system-ui"><a href="index.html" style="background:#0b0e1a;color:#f5c451;padding:4px 10px;border-radius:6px;text-decoration:none">← Home</a></div>',1)
        open(f'{site}/{dst}','w').write(h)
    shutil.copy(f'data_{q}.json',f'{site}/data/{q}.json')
shutil.copy(web+'/style.css',site+'/style.css')
wj=json.load(open('weeks.json'))
nav=open(web+'/nav.html').read()
def page(title,body,fn):
    open(f'{site}/{fn}','w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><link rel="stylesheet" href="style.css"></head><body>{nav}<div class="w">{body}<p class="m" style="margin-top:40px">Updated {wj["fetched"]} (nightly). Data: duels.ink, weeks {wj["pair"][0]} and {wj["pair"][1]}.</p></div></body></html>')
idx=open(web+'/index_body.html').read().replace('{{DATE}}',wj['fetched']).replace('{{W1}}',wj['pair'][0]).replace('{{W2}}',wj['pair'][1])
d=json.load(open('data_bo1.json'));d3=json.load(open('data_bo3.json'))
def top(dd):
    R=sorted(dd['decks'],key=lambda x:-x['ev']);return ' &gt; '.join(f'{x["n"]} ({x["ev"]:.1f})' for x in R[:4])
idx=idx.replace('{{TOP1}}',top(d)).replace('{{TOP3}}',top(d3))
page('Lorcana Core – Tournament Prep',idx,'index.html')
page('Community trends',open(f'{site}/trends_body.html').read(),'trends.html')
page('History',open(f'{site}/history_body.html').read(),'history.html')
page('What changed',open(f'{site}/changes_body.html').read(),'changes.html')
page('Tournament mode',open(web+'/tournament_body.html').read(),'tournament.html')
for f in ('trends_body.html','history_body.html','changes_body.html'):os.remove(f'{site}/{f}')
open(site+'/.nojekyll','w').write('')

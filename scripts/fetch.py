"""Download duels.ink data into ./work (cwd). Uses curl (python urllib is blocked by the site)."""
import json,subprocess,datetime,os,re,sys,time
from concurrent.futures import ThreadPoolExecutor
B='https://duels.ink'
def curl(url,out=None,tries=4):
    for i in range(tries):
        r=subprocess.run(['curl','-sS','--fail','--max-time','90','-A','Mozilla/5.0 (lorcana-meta nightly)',url],capture_output=True)
        if r.returncode==0 and r.stdout:
            if out:open(out,'wb').write(r.stdout)
            return r.stdout
        time.sleep(2*(i+1))
    return None
def jget(url,out=None):
    b=curl(url,out)
    return json.loads(b) if b else None
today=datetime.datetime.now(datetime.timezone.utc).date()
latest=today-datetime.timedelta(days=(today.weekday()+1)%7)   # most recent Sunday
def wk(n):return (latest-datetime.timedelta(days=7*n)).isoformat()
QS=['bo1','bo3']
def meta(q,period):return jget(f'{B}/api/stats/meta?queue=core-{q}&period={period}&era=current')
os.makedirs('wk',exist_ok=True)
# if the newest week has barely started, step back one week
probe=meta('bo1',f'week:{wk(0)}')
shift=1 if (not probe or probe['activity']['totalGames']<4000) else 0
pair=[wk(1+shift),wk(0+shift)];allw=[wk(i) for i in range(9+shift,-1+shift,-1)]
json.dump(dict(pair=pair,all=allw,fetched=today.isoformat()),open('weeks.json','w'))
print('weeks',pair,file=sys.stderr)
# card names
html=curl(B+'/').decode('utf8','ignore')
idx=re.findall(r'assets/index-[A-Za-z0-9_-]+\.js',html)
cd=None
for f in idx:
    js=(curl(f'{B}/{f}') or b'').decode('utf8','ignore')
    m=re.search(r'cards-data-[A-Za-z0-9_-]+\.js',js)
    if m:cd=m.group(0);break
if not cd:
    m=re.search(r'cards-data-[A-Za-z0-9_-]+\.js',html);cd=m.group(0) if m else None
if cd:curl(f'{B}/assets/{cd}','cards.js')
elif not os.path.exists('cards.js'):sys.exit('cards-data asset not found')
for q in QS:
    json.dump(meta(q,'weeks:'+','.join(pair)),open(f'm_{q}.json','w'))
    for w in pair:
        curl(f'{B}/api/stats/meta?queue=core-{q}&period=week:{w}&era=current',f'w_{q}_{w}.json')
    for w in allw:
        if w in pair:
            open(f'wk/core-{q}_{w}.json','w').write(open(f'w_{q}_{w}.json').read())
        else:
            curl(f'{B}/api/stats/meta?queue=core-{q}&period=week:{w}&era=current',f'wk/core-{q}_{w}.json')
    jobs=[]
    for w in pair:
        lst=jget(f'{B}/api/stats/cards?queue=core-{q}&period=week:{w}&era=current',f'cards_{q}_{w}.json')
        os.makedirs(f'cd_{q}_{w}',exist_ok=True)
        for c in lst['cards']:
            if c['games']>=200:jobs.append((q,w,c['cardId']))
    def one(j):
        q,w,c=j;curl(f'{B}/api/stats/cards/{c}?queue=core-{q}&period=week:{w}&era=current',f'cd_{q}_{w}/{c}.json')
    with ThreadPoolExecutor(4) as ex:list(ex.map(one,jobs))
    print(q,'cards',len(jobs),file=sys.stderr)
# community decks
os.makedirs('pub',exist_ok=True)
decks={};off=0
while True:
    j=jget(f'{B}/api/decks/community?limit=50&offset={off}&sort=newest&format=CoreConstructed')
    if not j or not j.get('decks'):break
    for d in j['decks']:decks[d['id']]=d
    off+=50
    if not j.get('meta',{}).get('hasMore'):break
json.dump(list(decks.values()),open('pub/decks.json','w'))
c=jget(f'{B}/api/profiles?limit=100');json.dump(c,open('pub/creators.json','w'))
print('community',len(decks),file=sys.stderr)

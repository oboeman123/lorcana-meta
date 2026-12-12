"""Real event results by ink pair from InkbornForge's public tournament-history API. cwd=work.
Usage: inkborn.py SITE_DIR CACHE_DIR. Caches each finished event (compact) in CACHE_DIR; writes SITE_DIR/data/inkborn.json."""
import json,subprocess,sys,os,time,collections,datetime
site,cache=sys.argv[1],sys.argv[2];os.makedirs(cache,exist_ok=True)
B='https://www.inkbornforge.com/api/tournament-history'
def get(q):
    for t in range(3):
        r=subprocess.run(['curl','-sS','--fail','--max-time','60','-A','lorcana-prep (nightly)',B+q],capture_output=True)
        if r.returncode==0 and r.stdout:return json.loads(r.stdout)
        time.sleep(3*(t+1))
    return None
m=json.load(open('m_bo3.json'))['meta'];era=m['eras']['currentEra']['startedAt'][:10]
L=get('?endpoint=events')
if not L:sys.exit('inkborn: events list unavailable')
today=datetime.date.today().isoformat();recent=(datetime.date.today()-datetime.timedelta(days=10)).isoformat()
EV=[e for e in L['events'] if e.get('gameplayFormat')=='Core Constructed' and e['eventDate']>=era]
out=[]
for e in EV:
    f=f"{cache}/{e['eventId']}.json"
    if os.path.exists(f) and e['eventDate']<recent:x=json.load(open(f))
    else:
        d=get(f"?endpoint=event&eventId={e['eventId']}");time.sleep(0.3)
        if not d:continue
        x=dict(id=e['eventId'],name=e['eventName'],url=e.get('eventUrl'),date=e['eventDate'],players=e['startingPlayerCount'],cut=e.get('topCutSize'),
               st=[[s['rank'],s['record'],bool(s.get('madeTopCut')),'/'.join(sorted(s['inks'])) if s.get('inks') else None] for s in d.get('standings',[])])
        json.dump(x,open(f,'w'),separators=(',',':'),ensure_ascii=False)
    out.append(x)
# only events where most players have known inks
use=[x for x in out if x['st'] and sum(1 for s in x['st'] if s[3])>=0.8*len(x['st'])]
P=collections.defaultdict(lambda:dict(n=0,w=0,l=0,d=0,cut=0,win=0,t8=0))
N=CUTN=0
for x in use:
    top=max(8,-(-len(x['st'])//8))  # top eighth of the event (at least top 8)
    for rk,rec,cut,ink in x['st']:
        cut=rk<=top
        if not ink or ink.count('/')!=1:continue
        w,l,dr=(int(v) for v in (rec.split('-')+['0','0'])[:3]);p=P[ink]
        p['n']+=1;p['w']+=w;p['l']+=l;p['d']+=dr;N+=1
        if cut:p['cut']+=1;CUTN+=1
        if rk==1:p['win']+=1
        if rk<=8:p['t8']+=1
# ladder decks per ink pair
lad=collections.defaultdict(list)
for q in ('bo3',):
    for dk in json.load(open(f'data_{q}.json'))['decks']:lad['/'.join(sorted(dk['colors']))].append(dk['short'])
rows=[]
for k,p in P.items():
    sh=p['n']/N;cs=p['cut']/CUTN if CUTN else 0
    rows.append(dict(inks=k,players=p['n'],share=100*sh,wr=100*p['w']/max(1,p['w']+p['l']),rec=f"{p['w']}-{p['l']}-{p['d']}",cut=p['cut'],cutshare=100*cs,conv=cs/sh if sh else 0,wins=p['win'],t8=p['t8'],ladder=lad.get(k,[])))
rows.sort(key=lambda r:-r['players'])
evs=[dict(name=x['name'],date=x['date'],players=x['players'],url=x['url'],winner=next((s[3] for s in x['st'] if s[0]==1),None)) for x in sorted(use,key=lambda x:x['date'],reverse=True)]
json.dump(dict(updated=today,era=era,events=evs,players=N,cutplayers=CUTN,rows=rows,checked=len(out)),open(f'{site}/data/inkborn.json','w'),separators=(',',':'),ensure_ascii=False)
print('inkborn ok events',len(out),'with inks',len(use),'players',N,file=sys.stderr)

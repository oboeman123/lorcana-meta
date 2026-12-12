"""Major events (Disney Lorcana Challenge, CCQ) from Ravensburger PlayHub's public API. cwd=work.
Usage: playhub.py SITE_DIR CACHE_DIR
Finds Core Constructed majors by name, caches final standings per finished event, reads the top decklists
where players submitted them (public deck pages), matches each list to a duels.ink ladder deck, and writes
SITE_DIR/data/playhub.json. Finished events and decks are cached in CACHE_DIR and never fetched again."""
import json,subprocess,sys,os,re,time,collections,urllib.parse,datetime
site,cache=sys.argv[1],sys.argv[2]
os.makedirs(cache+'/events',exist_ok=True);os.makedirs(cache+'/decks',exist_ok=True)
API='https://api.ravensburgerplay.com/api/v2';UA='lorcana-prep (personal deck tool; nightly)'
TOPN=32;MINP=64;TERMS=['CCQ','Challenge Championship','Disney Lorcana Challenge','Lorcana Challenge','DLC']
def curl(url,hdr=None):
    for t in range(3):
        cmd=['curl','-sS','--fail','--compressed','--max-time','60','-A',UA]+(['-H',hdr] if hdr else [])+[url]
        r=subprocess.run(cmd,capture_output=True)
        if r.returncode==0 and r.stdout:return r.stdout
        time.sleep(3*(t+1))
    return None
def jget(url):
    b=curl(url);time.sleep(0.4)
    try:return json.loads(b) if b else None
    except ValueError:return None
# ---- card names -> duels ids, inks
txt=open('cards.js',encoding='utf8',errors='ignore').read();NAME={};INK={}
for m in re.finditer(r'\{"id":"(\d+-\d+)","fullId":"[^"]*","sortNumber":\d+,"name":"((?:[^"\\]|\\.)*)","(?:title":"((?:[^"\\]|\\.)*)","fullName":"[^"]*","slug":"[^"]*","type":"|slug":"[^"]*","type":")(\w+)","colors":\[([^\]]*)\]',txt):
    n=m.group(2).replace('\\"','"')+((' - '+m.group(3).replace('\\"','"')) if m.group(3) else '')
    k=re.sub(r'[^a-z0-9]','',n.lower());NAME.setdefault(k,m.group(1));INK[m.group(1)]=re.findall(r'"(\w+)"',m.group(5))
def cid(n):return NAME.get(re.sub(r'[^a-z0-9]','',n.lower()))
# ---- ladder deck profiles (current era) for matching
M=json.load(open('m_bo1.json'));eras=M['meta']['eras'];DN={}
for q in ('bo1','bo3'):
    for d in json.load(open(f'data_{q}.json'))['decks']:DN[d['slug']]=d['n']
PROF=[];best={}
for p in M['profiles']:
    if p['sampleCount']>=30:PROF.append((p['archetypeSlug'],p['centroidCounts']))
def label(slug):
    if slug in DN:return DN[slug]
    p=next(p for p in M['profiles'] if p['archetypeSlug']==slug);return '/'.join(c.capitalize() for c in p['colors'])+' '+str(p.get('archetypeName') or '')
def classify(cards):
    cc=collections.Counter()
    for q,n in cards:
        i=cid(n)
        if i:cc[i]+=q
    b=(0,None)
    for s,cen in PROF:
        ov=sum(min(v,cen.get(k,0)) for k,v in cc.items())/60
        if ov>b[0]:b=(ov,s)
    inks=collections.Counter(c for k,v in cc.items() for c in INK.get(k,[]) for _ in range(v))
    ink='/'.join(sorted(c.capitalize() for c,_ in inks.most_common(2)))
    return (label(b[1]) if b[0]>=0.5 else ink+' (other)'),round(b[0],2),ink
def era_of(day):
    for e in [eras['currentEra']]+eras['pastEras']:
        if e['startedAt'][:10]<=day and (not e.get('endedAt') or day<e['endedAt'][:10]):return e['name']
    return 'older'
# ---- find majors
found={}
for t in TERMS:
    page=1
    while page<=10:
        d=jget(f"{API}/events/?game_slug=disney-lorcana&page_size=200&page={page}&name={urllib.parse.quote(t)}")
        if not d:break
        for r in d.get('results',[]):found[r['id']]=r
        if not d.get('next'):break
        page+=1
if not found:sys.exit('playhub: no events found')
fmt=lambda r:(r.get('gameplay_format') or {}).get('name')
EV=[r for r in found.values() if fmt(r)=='Core Constructed']
today=datetime.date.today().isoformat()
upcoming=sorted([dict(id=r['id'],name=r['name'],date=r['start_datetime'][:10],cap=r.get('capacity'),reg=r.get('registered_user_count'),where=r.get('full_address') or '',url=f"https://tcg.ravensburgerplay.com/events/{r['id']}")
                 for r in EV if r['display_status']=='upcoming' and (r.get('capacity') or 0)>=100],key=lambda x:x['date'])
done=[r for r in EV if r['display_status']=='complete' and (r.get('starting_player_count') or 0)>=MINP]
out=[];ndeck=0
for r in sorted(done,key=lambda r:r['start_datetime']):
    f=f"{cache}/events/{r['id']}.json"
    if os.path.exists(f):x=json.load(open(f))
    else:
        regs=[];page=1
        while page<=20:
            d=jget(f"{API}/events/{r['id']}/registrations/?page_size=250&page={page}")
            if not d:break
            regs+=d.get('results',[])
            if not d.get('next'):break
            page+=1
        if not regs:continue
        st=sorted([[g.get('final_place_in_standings') or 9999,g.get('matches_won',0),g.get('matches_lost',0),g.get('matches_drawn',0),g.get('deck_id')] for g in regs],key=lambda s:s[0])
        x=dict(id=r['id'],name=r['name'],date=r['start_datetime'][:10],players=r['starting_player_count'],st=st)
        json.dump(x,open(f,'w'),separators=(',',':'),ensure_ascii=False)
    x['era']=era_of(x['date']);x['url']=f"https://tcg.ravensburgerplay.com/events/{x['id']}"
    x['decks']=[]
    if any(s[4] for s in x['st']):
        for s in x['st'][:TOPN]:
            if not s[4]:continue
            df=f"{cache}/decks/{s[4]}.json"
            if os.path.exists(df):cards=json.load(open(df))
            else:
                b=curl(f"https://tcg.ravensburgerplay.com/decks/{s[4]}",'RSC: 1');time.sleep(0.5)
                if not b:continue
                t=b.decode('utf8','ignore')
                cards=[[int(q),n.replace('\\"','"')] for q,n in re.findall(r'"quantity":(\d+),"foil":\w+,"sort_order":\d+,"card":\{"id":"[^"]+","name":"(?:[^"\\]|\\.)*","display_name":"((?:[^"\\]|\\.)*)"',t)]
                if sum(q for q,_ in cards)<40:continue
                json.dump(cards,open(df,'w'),separators=(',',':'),ensure_ascii=False)
            arch,ov,ink=classify(cards);ndeck+=1
            if x['era']!=eras['currentEra']['name']:arch=ink  # older seasons: ladder decks differ, use ink pair
            x['decks'].append(dict(place=s[0],rec=f"{s[1]}-{s[2]}-{s[3]}",arch=arch,ov=ov,inks=ink,url=f"https://tcg.ravensburgerplay.com/decks/{s[4]}",cards=cards))
    out.append(x)

# ---- live events: ink colours are visible on pairings while an event runs; keep them and the results
os.makedirs(cache+'/live',exist_ok=True)
def round_matches(rid):
    out=[];page=1
    while page<=40:
        d=jget(f"{API}/tournament-rounds/{rid}/matches/paginated/?page_size=50&page={page}")
        if not d:break
        out+=d.get('results',[])
        if not d.get('next'):break
        page+=1
    return out
LIVE=[]
watch={r['id']:r for r in EV if r['display_status']=='inProgress' and max(r.get('starting_player_count') or 0,r.get('registered_user_count') or 0)>=MINP}
for f in os.listdir(cache+'/live'):
    i=int(f.split('.')[0])
    if i not in watch:
        x=json.load(open(f"{cache}/live/{f}"))
        if x.get('status')!='complete':
            r=jget(f"{API}/events/{i}/")
            if r:watch[i]=r
        else:LIVE.append(x)
for i,r in watch.items():
    f=f"{cache}/live/{i}.json";x=json.load(open(f)) if os.path.exists(f) else dict(id=i,inks={},res={})
    ev_=jget(f"{API}/events/{i}/") or r
    rounds=[(ph.get('phase_name'),rd) for ph in ev_.get('tournament_phases',[]) for rd in ph.get('rounds',[]) if rd.get('status')!='UPCOMING']
    for pn,rd in rounds:
        key=str(rd['id'])
        if x['res'].get(key,{}).get('done'):continue
        ms=round_matches(rd['id']);rr=[]
        for m in ms:
            for pm in m['player_match_relationships']:
                lab=(pm['user_event_status'].get('deck_descriptor_label') or {}).get('label')
                if lab:x['inks'][str(pm['player']['id'])]=lab
            if m.get('status')=='COMPLETE' and len(m.get('players') or [])==2:
                rr.append([m['players'][0],m['players'][1],m.get('winning_player')])
        x['res'][key]=dict(n=rd.get('round_number'),phase=pn,done=rd.get('status')=='COMPLETE',m=rr)
    x.update(name=ev_.get('name'),date=(ev_.get('start_datetime') or '')[:10],players=ev_.get('starting_player_count') or ev_.get('registered_user_count'),
             rounds=ev_.get('number_of_rounds'),status='complete' if ev_.get('display_status')=='complete' else 'live',url=f"https://tcg.ravensburgerplay.com/events/{i}")
    json.dump(x,open(f,'w'),separators=(',',':'))
    LIVE.append(x)
def live_summary(x):
    inks=x['inks'];P=collections.Counter(inks.values());W=collections.defaultdict(lambda:[0,0]);rec=collections.defaultdict(lambda:[0,0])
    for k,r in sorted(x['res'].items(),key=lambda kv:kv[1]['n'] or 0):
        for a,b,w in r['m']:
            for me,op in ((a,b),(b,a)):
                rec[me][0 if w==me else 1]+=(w is not None)
                ia,ib=inks.get(str(me)),inks.get(str(op))
                if ia and ib and ia!=ib and w is not None:W[ia][0 if w==me else 1]+=1
    played=max([r['n'] or 0 for r in x['res'].values() if r['done'] and r['phase']!='Phase 2']+[0])
    top=[p for p,(w,l) in rec.items() if l<=1 and w+l>=max(1,played)]
    T=collections.Counter(inks.get(str(p)) for p in top if inks.get(str(p)))
    rows=[[k.replace(', ','/'),P[k],W[k][0],W[k][1],T.get(k,0)] for k in P]
    rows.sort(key=lambda r:-r[1])
    return dict(id=x['id'],name=x['name'],date=x['date'],url=x['url'],status=x['status'],players=x['players'],withInks=len(inks),rounds=x['rounds'],played=played,topn=len(top),rows=rows)
LIVE=[live_summary(x) for x in sorted(LIVE,key=lambda x:x.get('date',''),reverse=True)[:4] if x.get('inks')]
# ---- summaries
ev=[];trend=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,0]))  # era -> arch -> [top32 lists, top8, wins]
for x in sorted(out,key=lambda x:x['date'],reverse=True):
    w=next((d for d in x['decks'] if d['place']==1),None)
    ev.append(dict(id=x['id'],name=x['name'],date=x['date'],era=x['era'],players=x['players'],url=x['url'],decks=len(x['decks']),
                   winner=w['arch'] if w else None,top=[dict(p=d['place'],a=d['arch'],r=d['rec'],u=d['url'],c=d['cards']) for d in x['decks'][:8]],
                   mix=collections.Counter(d['arch'] for d in x['decks']).most_common()))
    for d in x['decks']:
        t=trend[x['era']][d['arch']];t[0]+=1;t[1]+=d['place']<=8;t[2]+=d['place']==1
ERAS=[e['name'] for e in [eras['currentEra']]+eras['pastEras']]
tr=[dict(era=e,events=sum(1 for x in out if x['era']==e and x['decks']),lists=sum(v[0] for v in trend[e].values()),
         rows=sorted(([a]+v for a,v in trend[e].items()),key=lambda r:(-r[1],-r[2]))) for e in ERAS if trend.get(e)]
json.dump(dict(updated=today,current=eras['currentEra']['name'],events=ev,trend=tr,upcoming=upcoming,topn=TOPN,live=LIVE),open(f'{site}/data/playhub.json','w'),separators=(',',':'),ensure_ascii=False)
print('playhub ok majors',len(out),'with decks',sum(1 for x in out if x['decks']),'decks',ndeck,'upcoming',len(upcoming),file=sys.stderr)

"""Community / creator decklist trend analysis -> site/trends.html + data/community/DATE.json (cwd=work)."""
import json,re,collections,sys,html,datetime,os
e=html.escape
site,store=sys.argv[1],sys.argv[2]
wj=json.load(open('weeks.json'));today=datetime.date.fromisoformat(wj['fetched'])
txt=open('cards.js',encoding='utf8',errors='ignore').read()
C={}
for m in re.finditer(r'\{"id":"(\d+-\d+)","fullId":"[^"]*","sortNumber":\d+,"name":"((?:[^"\\]|\\.)*)","(?:title":"((?:[^"\\]|\\.)*)","fullName":"[^"]*","slug":"[^"]*","type":"|slug":"[^"]*","type":")(\w+)","colors":\[([^\]]*)\],"cost":(\d+)',txt):
    C[m.group(1)]=dict(n=m.group(2).replace('\\"','"'),t=(m.group(3) or '').replace('\\"','"'),cost=int(m.group(6)))
def nm(i):
    c=C.get(i);return i if not c else c['n']+(' – '+c['t'] if c['t'] else '')
D=json.load(open('pub/decks.json'))
CR={c['handle'] for c in json.load(open('pub/creators.json'))['creators']}
data=json.load(open('data_bo1.json'));NAME={x['slug']:x['n'] for x in data['decks']}
m=json.load(open('m_bo1.json'))
for p in m['profiles']:NAME.setdefault(p['archetypeSlug'],'/'.join(x.capitalize() for x in p['colors'])+' '+str(p.get('archetypeName') or ''))
prof=[(p['archetypeSlug'],p['centroidCounts'],p['sampleCount']) for p in m['profiles'] if p['sampleCount']>=30]
games=collections.Counter()
for p in m['profiles']:games[p['archetypeSlug']]+=p['gamesPlayed']
rank=[s for s,_ in games.most_common()]
for x in D:x['c']=collections.Counter(i['cardId'] for i in x['deckEntries'])
def serious(x):return x['valid'] and len(x['colors'])==2 and x['cardCount']>=60 and 12<=len(x['c'])<=30 and max(x['c'].values())<=4
S=[x for x in D if serious(x)]
for x in S:
    b=(0,None)
    for s,cc,n in prof:
        ov=sum(min(v,cc.get(k,0)) for k,v in x['c'].items())/60
        if ov>b[0]:b=(ov,s)
    x['sim'],x['arch']=b
def cred(x):
    w=x.get('wr') or {}
    return x['sim']>=0.5 or x['copyCount']>=5 or x['likeCount']>=2 or ((w.get('games',0) or 0)>=50 and (w.get('winRate') or 0)>=50) or x['ownerHandle'] in CR
Cs=[x for x in S if cred(x)]
d14=(today-datetime.timedelta(days=14)).isoformat();d42=(today-datetime.timedelta(days=42)).isoformat()
R=[x for x in Cs if x['createdAt'][:10]>=d14];P=[x for x in Cs if d42<=x['createdAt'][:10]<d14]
def inc(g):
    c=collections.Counter()
    for x in g:
        for k in x['c']:c[k]+=1
    return {k:v/len(g) for k,v in c.items()} if g else {}
ir,ip=inc(R),inc(P)
tot=sum(n for _,_,n in prof);il=collections.Counter()
for s,cc,n in prof:
    for k in cc:il[k]+=n/tot
cen={s:cc for s,cc,n in prof}
def dl(x,t=None):return f'<a href="https://duels.ink/decks/{x["id"]}/view" target="_blank" rel="noopener">{e(t or x["name"])}</a>'
def pct(v):return f'{v*100:.0f}%'
def tbl(head,rows):return '<table><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</table>'
rise=sorted([k for k in ir if ir[k]>=0.05],key=lambda k:-(ir[k]-ip.get(k,0)))[:14]
fall=sorted([k for k in ip if ip[k]>=0.05],key=lambda k:-(ip[k]-ir.get(k,0)))[:8]
sur=sorted([k for k in ir if ir[k]>=0.07 and il.get(k,0)<=0.04],key=lambda k:-ir[k])[:12]
arch=[]
for s in rank[:12]:
    g=[x for x in R+P if x['arch']==s and x['sim']>=0.6 and x['createdAt'][:10]>=(today-datetime.timedelta(days=28)).isoformat()]
    if len(g)<5:continue
    ii=inc(g);out=[f'{e(nm(k))} {pct(v)}' for k,v in sorted(ii.items(),key=lambda t:-t[1]) if v>=0.3 and cen[s].get(k,0)==0][:5]
    ex=max(g,key=lambda x:(x['copyCount'],x['likeCount'],x['updatedAt']))
    if out:arch.append((NAME.get(s,s),len(g),', '.join(out),dl(ex)))
eng=[x for x in S if x['sim']<0.5 and x['updatedAt'][:10]>=d42 and (x['copyCount']>=100 or ((x.get('wr') or {}).get('games',0) or 0)>=500)]
eng.sort(key=lambda x:-x['copyCount'])
def wrs(x):
    w=x.get('wr') or {}
    return '–' if not w.get('winRate') else f"{w['winRate']:.1f}% ({w['games']:,} g)"
cre=[x for x in S if x['ownerHandle'] in CR and (x.get('wr') or {}).get('games',0)>=50 and x['updatedAt'][:10]>=d42]
cre.sort(key=lambda x:-(x['wr']['winRate'] or 0))
page=f'''<h1>Community decklist trends</h1><p class="m dt">{len(D)} public Core decks. Kept {len(S)} valid 60-card, 2-ink, 4-copy-max decks with 12–30 distinct cards (removes singleton and joke piles); {len(Cs)} are credible (≥50% overlap with a ladder deck, real engagement, or creator-made). Compared {len(R)} decks created in the last 14 days with {len(P)} created 14–42 days ago. Community win rates are small samples across all ranks.</p>
<h2>Rising cards</h2>{tbl(['Card','Last 14d','Before','On ladder'],[(e(nm(k)),pct(ir[k]),pct(ip.get(k,0)),pct(il.get(k,0))) for k in rise])}
<h2>Falling cards</h2>{tbl(['Card','Last 14d','Before','On ladder'],[(e(nm(k)),pct(ir.get(k,0)),pct(ip[k]),pct(il.get(k,0))) for k in fall])}
<h2>Surprise tech (common in community, rare on ladder)</h2>{tbl(['Card','Community','Ladder','Cost'],[(e(nm(k)),pct(ir[k]),pct(il.get(k,0)),C.get(k,{}).get('cost','?')) for k in sur]) if sur else '<p class="m">None right now.</p>'}
<h2>Cards in recent builds of each ladder deck that the ladder core does not run</h2>{tbl(['Deck','Builds','Cards (share of builds)','Example build'],arch)}
<h2>Engaged decks that do not match a ladder deck</h2>{tbl(['Deck','Inks','Copies','Tracked WR','Closest ladder deck'],[(dl(x),'/'.join(x['colors']),x['copyCount'],wrs(x),e(NAME.get(x['arch'],'?'))+f" ({x['sim']:.0%})") for x in eng[:12]])}
<h2>Creator decks with 50+ tracked games</h2>{tbl(['Creator','Deck','Closest ladder deck','Tracked WR'],[(e(x['ownerHandle']),dl(x),e(NAME.get(x['arch'],'?')),wrs(x)) for x in cre[:15]])}'''
open(f'{site}/trends_body.html','w').write(page)
os.makedirs(store,exist_ok=True)
json.dump(dict(date=wj['fetched'],n=len(Cs),recent=len(R),inc_recent={k:round(v,3) for k,v in ir.items() if v>=0.03},names={k:nm(k) for k in ir if ir[k]>=0.03}),open(f'{store}/{wj["fetched"]}.json','w'),separators=(',',':'))
print('community ok',len(S),len(Cs),len(R),len(P))

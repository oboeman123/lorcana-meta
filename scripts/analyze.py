import json,collections,glob,math,re,sys,os
Q=sys.argv[1]
WJ=json.load(open('weeks.json'));W2=WJ['pair']
d=json.load(open(f'm_{Q}.json'))
txt=open('cards.js',encoding='utf8',errors='ignore').read()
C={}
for m in re.finditer(r'\{"id":"(\d+-\d+)","fullId":"[^"]*","sortNumber":\d+,"name":"((?:[^"\\]|\\.)*)","(?:title":"((?:[^"\\]|\\.)*)","fullName":"[^"]*","slug":"[^"]*","type":"|slug":"[^"]*","type":")(\w+)","colors":\[([^\]]*)\],"cost":(\d+)',txt):
    C[m.group(1)]=dict(n=m.group(2).replace('\\"','"'),t=(m.group(3) or '').replace('\\"','"'),type=m.group(4),cost=int(m.group(6)))
def cn(i,full=False):
    c=C.get(i)
    if not c:return i
    return c['n']+(' - '+c['t'] if c['t'] and full else '')
def short(i):
    c=C.get(i)
    if not c:return i
    return c['n']+(' ('+c['t']+')' if c['t'] and False else '')
NAMES={'amber-sapphire-grandmother-mowgli':'Detectives','amethyst-steel-demona-tinker':'Amethyst/Steel Midrange','emerald-steel-he-hurled':'Emerald/Steel','amber-emerald-max-goof-tod':'Circle of Life','amber-steel-lilo-mr-manchas':'Rockstar Aggro','amber-emerald-mother-aurora':'Aggro Songs','amethyst-ruby-demona-cheshire':'Amethyst/Ruby Midrange','emerald-ruby-retro':'Action Retro','amethyst-emerald-under':'Retro Device','amber-emerald-thomas':'Princess Aggro','amber-amethyst-horseman-demona':'Amber/Amethyst Midrange','emerald-sapphire-mickey-develop':'Emerald/Sapphire Mickey','amber-sapphire-moana':'Amber/Sapphire Control','sapphire-steel-minnie-cinder':'Sapphire/Steel Minnie','amber-ruby-look-angel':'Amber/Ruby'}
CARDSLUG={'amber-sapphire-grandmother-mowgli':'detectives','amber-emerald-max-goof-tod':'circle-of-life','amber-steel-lilo-mr-manchas':'rockstar-aggro','amber-emerald-mother-aurora':'aggro-songs','emerald-ruby-retro':'action-retro','amethyst-emerald-under':'retro-device','amber-emerald-thomas':'princess-aggro'}
SHORT={'Amethyst/Steel Midrange':'Amethyst/Steel','Amethyst/Ruby Midrange':'Amethyst/Ruby','Amber/Amethyst Midrange':'Amber/Amethyst','Emerald/Sapphire Mickey':'Emerald/Sapph.','Amber/Sapphire Control':'Amber/Sapph. Ctrl','Sapphire/Steel Minnie':'Sapph./Steel','Rockstar Aggro':'Rockstar','Princess Aggro':'Princess','Circle of Life':'Circle of Life'}
P=d['profiles'];id2={p['id']:p['archetypeSlug'] for p in P}
G=collections.defaultdict(list)
for p in P:G[p['archetypeSlug']].append(p)
games=collections.Counter();wins=collections.Counter()
for p in P:games[p['archetypeSlug']]+=p['gamesPlayed'];wins[p['archetypeSlug']]+=p['wins']
T=sum(games.values())
def name(s):
    if s in NAMES:return NAMES[s]
    p=max(G[s],key=lambda p:p['sampleCount']);return '/'.join(x.capitalize() for x in p['colors'])+' '+str(p.get('archetypeName') or '')
order=[s for s,_ in games.most_common()]
top10=order[:10];top12=order[:12]
MINN={'bo1':150,'bo3':100}[Q]
# matchup stats
M=collections.defaultdict(lambda:dict(g=0,w=0,fg=0,fw=0,dg=0,dw=0))
for a in d['archetypeMatchups']:
    A,B=id2.get(a['archetypeIdA']),id2.get(a['archetypeIdB'])
    g,wa,fg,fw=a['games'],a['winsA'],a['firstPlayerGames'],a['firstPlayerWins']
    if A:
        x=M[(A,B)] if B else None
        if B:
            x['g']+=g;x['w']+=wa;x['fg']+=fg;x['fw']+=fw;x['dg']+=g-fg;x['dw']+=wa-fw
    if B and A and A!=B:
        x=M[(B,A)];x['g']+=g;x['w']+=g-wa;x['fg']+=g-fg;x['fw']+=(g-fg)-(wa-fw);x['dg']+=fg;x['dw']+=fg-fw
tot=collections.defaultdict(lambda:dict(g=0,w=0,fg=0,fw=0,dg=0,dw=0))
for (A,B),x in M.items():
    for k in x:tot[A][k]+=x[k]
    if A==B:
        pass
# weekly trend
weeks=WJ['all']
trend={}
for w in weeks:
    try:wd=json.load(open(f'wk/core-{"bo1" if Q=="bo1" else "bo3"}_{w}.json'))
    except:continue
    g=collections.Counter()
    for p in wd['profiles']:g[p['archetypeSlug']]+=p['gamesPlayed']
    t=sum(g.values());trend[w]={s:100*g[s]/t for s in g}
weeks=[w for w in weeks if w in trend]
def wr(x,a,b):return 100*x[a]/x[b] if x[b] else None
WK=[json.load(open(f'w_{Q}_{w}.json')) for w in W2]
WG=[]
for wd in WK:
    g=collections.defaultdict(list)
    for p in wd['profiles']:g[p['archetypeSlug']].append(p)
    WG.append(g)
# opening aggregate
def agg_open(slug,key):
    a=collections.defaultdict(collections.Counter)
    for wd,g in zip(WK,WG):
        for p in g.get(slug,[]):
            for cid,v in wd['archetypeOpening'][key].get(p['id'],{}).items():
                for k,n in v.items():a[cid][k]+=n
    return a
MINOP={'bo1':(60,30),'bo3':(45,22)}[Q]
def hand(agg,core):
    kept=sum(v['keptN'] for v in agg.values());base=sum(v['keptWonN'] for v in agg.values())/max(kept,1)
    cand=[]
    for cid,v in agg.items():
        if cid not in C or cid not in core or v['inOpenerN']<MINOP[0] or v['keptN']<MINOP[1]:continue
        kr=v['keptN']/v['inOpenerN']
        if kr<(0.3 if C[cid]['cost']>=5 else 0.2):continue
        shr=(v['keptWonN']+20*base)/(v['keptN']+20)
        cand.append(dict(id=cid,cost=C[cid]['cost'],sc=shr-base,wr=v['keptWonN']/v['keptN'],kr=kr,n=v['keptN']))
    cand.sort(key=lambda c:-c['sc'])
    quota={0:2,1:2,2:2,3:2,4:2,5:1}
    def bucket(c):
        k=c['cost'];return 0 if k<=1 else 1 if k==2 else 2 if k==3 else 3 if k==4 else 4 if k==5 else 5
    quota={0:2,1:2,2:2,3:1,4:1,5:1}
    used=collections.Counter();pick=[]
    for c in cand:
        b=bucket(c)
        if used[b]<quota[b] and len(pick)<7:used[b]+=1;pick.append(c)
    for c in cand:
        if len(pick)>=7:break
        if c not in pick and (bucket(c)<5 or not any(bucket(x)==5 for x in pick)):pick.append(c)
    pick.sort(key=lambda c:(c['cost'],-c['sc']))
    best=sorted(cand,key=lambda c:-c['sc'])[:3]
    mull=[]
    for cid,v in agg.items():
        if cid in C and cid in core and v['keptN']>=MINOP[1] and v['tossedN']>=MINOP[1]:
            k=v['keptWonN']/v['keptN'];t=v['tossedWonN']/v['tossedN']
            if t-k>=5 or k-base<=-0.05:mull.append((t-k,cid,k,t))
    mull.sort(reverse=True)
    return base,pick,best,mull[:3],{c['id']:c for c in cand}
def why(base,pick,best,mull):
    s=f"Baseline for kept hands {100*base:.1f}%. Best kept cards: "+', '.join(f"{cn(c['id'],True)} {100*c['wr']:.1f}% (n={c['n']})" for c in best)+'.'
    if mull:s+=' Mulligan: '+', '.join(f"{cn(cid,True)} ({100*k:.0f}% kept vs {100*t:.0f}% tossed)" for _,cid,k,t in mull)+'.'
    return s
# tech cards merged over two weeks
def tech(slug):
    cs=CARDSLUG.get(slug,slug);rows=[]
    agg=collections.defaultdict(lambda:dict(dk=0,pdk=0,g=0,w=0,pg=0,pw=0,cp=0))
    for w in W2:
        for fn in glob.glob(f'cd_{Q}_{w}/*.json'):
            try:j=json.load(open(fn))
            except:continue
            for a in j.get('archetypes',[]):
                if a['slug']==cs:
                    x=agg[j['cardId']];x['dk']+=a['decks'];x['pdk']+=a['poolDecks'];x['g']+=a['games'];x['w']+=a['winRate']*a['games']/100;x['pg']+=a['poolGames'];x['pw']+=a['poolWinRate']*a['poolGames']/100;x['cp']+=a['avgCopies']*a['decks']
    minG={'bo1':400,'bo3':250}[Q]
    for cid,x in agg.items():
        inc=100*x['dk']/x['pdk'] if x['pdk'] else 0
        if inc>=92 or inc<3 or x['g']<minG:continue
        wrv=100*x['w']/x['g'];pool=100*x['pw']/x['pg'];lift=wrv-pool;z=lift/(100*math.sqrt(.25/x['g']))
        rows.append(dict(id=cid,incl=inc,wr=wrv,lift=lift,z=z,g=x['g'],cop=x['cp']/x['dk']))
    rows.sort(key=lambda r:-r['lift'])
    return rows
# build deck records
decks=[]
for slug in top10:
    l=sorted(G[slug],key=lambda p:-p['sampleCount']);g=games[slug];w=wins[slug];t=tot[slug]
    otp=wr(t,'fw','fg');otd=wr(t,'dw','dg')
    # turns
    wt=wn=lt=ln=0
    for wd,gg in zip(WK,WG):
      for p in gg.get(slug,[]):
        cu=wd['archetypeOpening']['curves'].get(p['id'])
        if not cu:continue
        wn+=cu['winN'];ln+=cu['lossN']
        wt+=sum(v['n'] for v in cu['winCurve'].values())
        lt+=sum(v['n'] for v in cu['lossCurve'].values())
    tw=wt/wn if wn else 0;tl=lt/ln if ln else 0
    # matchups vs top12
    mu=[]
    for o in top12:
        x=M[(slug,o)]
        mir=(o==slug)
        if x['g']>=MINN or mir:
            mu.append(dict(o=o,name=name(o),share=100*games[o]/T,wr=50.0 if mir else wr(x,'w','g'),n=x['g'],otp=wr(x,'fw','fg') if not mir else None,otd=wr(x,'dw','dg') if not mir else None,mirror=mir))
        else: mu.append(dict(o=o,name=name(o),share=100*games[o]/T,wr=None,n=x['g'],otp=None,otd=None,mirror=False))
    num=den=0
    for m in mu:
        if not m['mirror'] and m['wr'] is not None:num+=m['share']*m['wr'];den+=m['share']
    ev=num/den if den else None
    cov=den/sum(m['share'] for m in mu if not m['mirror'])*100
    # practice weights
    for m in mu:
        m['w']=m['share']*max(0.15,(60-(m['wr'] if m['wr'] is not None else 50))/10)
    sw=sum(m['w'] for m in mu)
    for m in mu:m['prac']=100*m['w']/sw
    # decklist
    prof=l[0]
    dl=[]
    for cid,n in prof['centroidCounts'].items():
        c=C.get(cid,dict(n=cid,t='',type='?',cost=99));dl.append(dict(id=cid,cnt=n,name=c['n'],t=c['t'],type=c['type'],cost=c['cost']))
    dl.sort(key=lambda r:(r['cost'],r['name']))
    avgc=sum(r['cnt']*r['cost'] for r in dl if r['cost']<99)/sum(r['cnt'] for r in dl)
    hi=sum(r['cnt'] for r in dl if 6<=r['cost']<99);lo=sum(r['cnt'] for r in dl if r['cost']<=2)
    core={cid for cid,n in prof['centroidCounts'].items() if n>=2}
    ho=hand(agg_open(slug,'cardsOnPlay'),core);hd=hand(agg_open(slug,'cardsOnDraw'),core)
    tr={w:trend[w].get(slug,0) for w in trend}
    decks.append(dict(slug=slug,n=name(slug),short=SHORT.get(name(slug),name(slug)),colors=sorted({c for p in G[slug] for c in p['colors']}) if False else l[0]['colors'],
      share=100*g/T,wr=100*w/g,gwr=wr(t,'w','g'),otp=otp,otd=otd,swing=otp-otd,tw=tw,tl=tl,ev=ev,cov=cov,mu=mu,
      main=dict(n=prof['sampleCount'],tot=sum(p['sampleCount'] for p in l)),dl=dl,avgc=avgc,hi=hi,lo=lo,
      play=dict(base=ho[0],hand=[(cn(c['id'],True),c['cost']) for c in ho[1]],why=why(ho[0],ho[1],ho[2],ho[3])),
      draw=dict(base=hd[0],hand=[(cn(c['id'],True),c['cost']) for c in hd[1]],why=why(hd[0],hd[1],hd[2],hd[3])),
      tech=[dict(name=cn(r['id'],True),cost=C.get(r['id'],{}).get('cost','?'),**{k:v for k,v in r.items() if k!='id'}) for r in tech(slug)],trend=tr))
field=dict(wk=W2,games=d['activity']['totalGames'],matches=d['activity'].get('totalMatches'),otp=d['activity']['playDrawStats']['first'],period=d['meta']['period'],top10share=sum(x['share'] for x in decks))
# matrix among top12
mat=[[ (None if M[(a,b)]['g']<MINN and a!=b else (50.0 if a==b else wr(M[(a,b)],'w','g'))) for b in top12] for a in top10]
json.dump(dict(decks=decks,field=field,top12=[name(s) for s in top12],top12short=[SHORT.get(name(s),name(s)) for s in top12],mat=mat,top12share=[100*games[s]/T for s in top12]),open(f'data_{Q}.json','w'),indent=1)
print(Q,field)
for x in sorted(decks,key=lambda x:-x['ev']):print(f"{x['n']:26} sh {x['share']:5.1f} wr {x['wr']:5.1f} EV {x['ev']:5.1f} cov {x['cov']:3.0f} otp {x['otp']:5.1f} otd {x['otd']:5.1f} turns {x['tw']:.1f}/{x['tl']:.1f} tech {len(x['tech'])}")

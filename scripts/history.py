"""Build site/history_body.html and site/changes_body.html from data/snapshots (args: snapshots_dir site_dir)."""
import json,glob,sys,html,os
e=html.escape
sd,site=sys.argv[1:3]
S=[json.load(open(f)) for f in sorted(glob.glob(sd+'/*.json'))]
def spark(vals,w=160,h=36,col='#f5c451'):
    v=[x for x in vals if x is not None]
    if len(v)<2:return '<span class="m">–</span>'
    lo,hi=min(v),max(v);rg=(hi-lo) or 1
    pts=' '.join(f'{i*(w-4)/(len(vals)-1)+2:.1f},{h-3-(x-lo)/rg*(h-6):.1f}' for i,x in enumerate(vals) if x is not None)
    return f'<svg width="{w}" height="{h}"><polyline fill="none" stroke="{col}" stroke-width="2" points="{pts}"/></svg>'
def get(s,q,slug,k):
    for d in s[q]['decks']:
        if d['slug']==slug:return d[k]
hist=''
for q in ('bo1','bo3'):
    last=S[-1][q]['decks'];order=sorted(last,key=lambda d:-d['ev'])
    hist+=f'<h2>{q.upper()} – daily history ({len(S)} snapshot{"s" if len(S)!=1 else ""})</h2><table><tr><th>Deck</th><th>Exp. WR now</th><th>Expected WR vs field</th><th>Share now</th><th>Share</th><th>On play / draw</th></tr>'
    for d in order:
        ev=[get(s,q,d['slug'],'ev') for s in S];sh=[get(s,q,d['slug'],'share') for s in S]
        hist+=f'<tr><td>{e(d["n"])}</td><td><b>{d["ev"]:.1f}%</b></td><td>{spark(ev)}</td><td>{d["share"]:.1f}%</td><td>{spark(sh,col="#4cd08a")}</td><td>{d["otp"]:.0f} / {d["otd"]:.0f}</td></tr>'
    hist+='</table>'
ch=''
if len(S)<2:
    ch='<p class="m">Only one snapshot so far. Day-over-day changes appear after the next nightly run.</p>'
else:
    def idx(days):
        import datetime
        t=datetime.date.fromisoformat(S[-1]['date'])-datetime.timedelta(days=days)
        c=[s for s in S if datetime.date.fromisoformat(s['date'])<=t]
        return c[-1] if c else None
    for label,ref in (('since yesterday',S[-2]),('since ~7 days ago',idx(7))):
        if not ref or ref is S[-1]:continue
        ch+=f'<h2>Change {label} ({ref["date"]} → {S[-1]["date"]})</h2>'
        for q in ('bo1','bo3'):
            rows=[]
            for d in S[-1][q]['decks']:
                o=next((x for x in ref[q]['decks'] if x['slug']==d['slug']),None)
                if not o:rows.append((d['n'],d['ev'],None,d['share'],None,'new in top 10'));continue
                rows.append((d['n'],d['ev'],d['ev']-o['ev'],d['share'],d['share']-o['share'],''))
            rows.sort(key=lambda r:-abs(r[2] or 9))
            ch+=f'<h3>{q.upper()}</h3><table><tr><th>Deck</th><th>Exp. WR</th><th>Δ</th><th>Share</th><th>Δ</th><th></th></tr>'
            for n,ev,dv,sh,ds,note in rows:
                f=lambda v:'–' if v is None else f'<span class="{"up" if v>0.3 else "dn" if v<-0.3 else ""}">{v:+.1f}</span>'
                ch+=f'<tr><td>{e(n)}</td><td>{ev:.1f}%</td><td>{f(dv)}</td><td>{sh:.1f}%</td><td>{f(ds)}</td><td>{note}</td></tr>'
            ch+='</table>'
            # flipped matchups
            flips=[]
            a,b=S[-1][q],ref[q]
            for i,d in enumerate(a['decks']):
                oi=next((k for k,x in enumerate(b['decks']) if x['slug']==d['slug']),None)
                if oi is None:continue
                for j,nm in enumerate(a['top12']):
                    if nm in b['top12']:
                        jj=b['top12'].index(nm);v1,v0=a['mat'][i][j],b['mat'][oi][jj]
                        if v1 is not None and v0 is not None and abs(v1-v0)>=3 and i!=j:flips.append((abs(v1-v0),f'{d["short"]} vs {nm}: {v0:.0f}% → {v1:.0f}%'))
            flips.sort(reverse=True)
            if flips:ch+='<p><b>Matchups moving 3+ points:</b> '+' · '.join(e(t) for _,t in flips[:8])+'</p>'
            # tech moves
            tm=[]
            for d in S[-1][q]['decks']:
                o=next((x for x in ref[q]['decks'] if x['slug']==d['slug']),None)
                if not o:continue
                old={t[0] for t in o['tech'][:5] if t[1]>=0.8};new={t[0] for t in d['tech'][:5] if t[1]>=0.8}
                for t in new-old:tm.append(f'{d["short"]}: +{t}')
                for t in old-new:tm.append(f'{d["short"]}: –{t}')
            if tm:ch+='<p><b>Tech list changes:</b> '+' · '.join(e(t) for t in tm[:10])+'</p>'
open(site+'/history_body.html','w').write(hist);open(site+'/changes_body.html','w').write(ch)

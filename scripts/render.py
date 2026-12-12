import json,sys,html,collections
e=html.escape
Q=sys.argv[1];FMT={'bo1':'BO1','bo3':'BO3'}[Q];RAWL='Match WR' if Q=='bo3' else 'Raw WR'
S=json.load(open(f'data_{Q}.json'));D=S['decks'];F=S['field']
import os
IMG=json.load(open('cardimg.json')) if os.path.exists('cardimg.json') else {}
INK={'amber':'#f2b134','amethyst':'#9b6bd1','emerald':'#2fa86a','ruby':'#d8434f','sapphire':'#3f86d6','steel':'#8a96a3'}
def dots(c):return ''.join(f'<i class="dot" style="background:{INK[x]}"></i>' for x in c)
def heat(v):
    if v is None:return '#f1efe9'
    t=max(-1,min(1,(v-50)/15))
    a=(217,83,79) if t<0 else (46,158,95)
    k=abs(t);r=[int(255+(a[i]-255)*k) for i in range(3)]
    return f'rgb({r[0]},{r[1]},{r[2]})'
def tag(v):
    if v is None:return '–'
    return 'Favored' if v>=54 else 'Unfavored' if v<=46 else 'Close'
R=sorted(D,key=lambda x:-x['ev']);rank={x['slug']:i+1 for i,x in enumerate(R)}
wk=sorted(next(iter(D))['trend'].keys())
def dtrend(x):
    t=x['trend'];ws=sorted(t);return t[ws[-1]]-t[ws[-4]]
def sh(x):return x['share']
# ------- derived text
def how(x):
    tw,tl=x['tw'],x['tl']
    if tw+0.4<tl:pace=f"Wins fast and loses slow ({tw:.1f} turns in wins vs {tl:.1f} in losses): it has to close the game before the opponent stabilizes."
    elif tw>tl+0.7:pace=f"Wins the long games ({tw:.1f} turns in wins vs {tl:.1f} in losses): it survives early pressure and takes over late."
    else:pace=f"Wins and loses at a similar pace ({tw:.1f} vs {tl:.1f} turns), a steady midrange deck."
    if x['swing']>=16:sw=f"Very dependent on going first ({x['otp']:.1f}% on the play vs {x['otd']:.1f}% on the draw)."
    elif x['swing']<=7:sw=f"Plays well from either seat ({x['otp']:.1f}% play, {x['otd']:.1f}% draw)."
    else:sw=f"Moderate play/draw dependence ({x['otp']:.1f}% / {x['otd']:.1f}%)."
    return f"{pace} {sw} Main list averages {x['avgc']:.1f} cost, {x['lo']} cards at cost 2 or less and {x['hi']} at cost 6+."
def mus(x):
    m=[a for a in x['mu'] if a['wr'] is not None and not a['mirror']];m.sort(key=lambda a:a['wr'])
    return m[:3],m[::-1][:3]
def okey(x,sidekey):return x[sidekey]
def handtxt(h):return ' · '.join(f"{e(n)} ({c})" for n,c in h['hand'])
# ------- takeaways
best=R[0];most=max(D,key=lambda x:x['share'])
sw=sorted(D,key=lambda x:-x['swing'])
rise=sorted(D,key=lambda x:-dtrend(x));
close=[x for x in R if R[0]['ev']-x['ev']<=1.5]
TK=[f"{len(close)} decks ({', '.join(x['n'] for x in close)}) are within 1.5 points of the best expected win rate. That is inside the margin of error, so treat them as a tie and choose among them by matchup profile, play/draw dependence and how well you can pilot them.",
 f"By expected win rate against the top-12 field (weighted by how often each deck is played), the best decks are {R[0]['n']} ({R[0]['ev']:.1f}%), {R[1]['n']} ({R[1]['ev']:.1f}%) and {R[2]['n']} ({R[2]['ev']:.1f}%). The worst is {R[-1]['n']} ({R[-1]['ev']:.1f}%).",
 f"The most-played deck, {most['n']} ({most['share']:.1f}% of the field), is #{rank[most['slug']]} by expected win rate at {most['ev']:.1f}%. {RAWL} ({most['wr']:.1f}%) flatters it because it includes games against weak off-meta decks.",
 f"Biggest play/draw swings: {sw[0]['n']} ({sw[0]['swing']:.1f} pts) and {sw[1]['n']} ({sw[1]['swing']:.1f}). Smallest: {sw[-1]['n']} ({sw[-1]['swing']:.1f}) and {sw[-2]['n']} ({sw[-2]['swing']:.1f}).",
 f"Rising (share change over the last 3 weeks): {', '.join(f'{x['n']} ({dtrend(x):+.1f} pts)' for x in rise[:3])}. Falling: {', '.join(f'{x['n']} ({dtrend(x):+.1f} pts)' for x in rise[::-1][:3])}. The most recent week is partial.",
 f"The top 10 decks make up {F['top10share']:.0f}% of decks played. The field wins {F['otp']:.1f}% of games on the play."]
METHOD=[f"Data: duels.ink Core {FMT}, two weeks starting {F['wk'][0]} and {F['wk'][1]} ({F['games']:,} games). The second week was still in progress when pulled. Variants of the same deck are combined.",
 "Expected win rate vs field: each matchup's win rate (matchups with at least %d games) weighted by the opponent's share of the top-12 decks, excluding the mirror and renormalized. It does not include decks outside the top 12."%({'bo1':150,'bo3':100}[Q]),
 "Matchup win rates carry a margin of error of roughly +/-3 to 7 points depending on games; treat 3 points or less as a tie.",
 "Play/draw win rates and matchup win rates are game-level, rebuilt from the matchup table."+(" Match WR is the share of best-of-3 matches won." if Q=="bo3" else "")+" In BO3 games 2 and 3 the previous loser usually chooses, so they are not pure coin-flip splits.",
 "Opening hands: win rate when a card is kept in the opening hand versus the deck's baseline kept-hand win rate. Hands are built by choosing the highest shrunk win-rate cards while keeping a sensible curve; differences under about 3 points are noise.",
 "Tech cards: flex cards (3-92% of lists) ranked by the deck's win rate with the card minus its overall win rate, across all opponents. No mirror or card-by-matchup data exists. A star marks picks at about 2 standard errors or more. Players who run odd cards may also be better players.",
 "Practice time: share of the opponent x how far the matchup win rate is below 60%, normalized to 100%."]
# ------- shared css
CSS="""*{box-sizing:border-box;margin:0;padding:0}body{font-family:'Helvetica Neue',Arial,sans-serif;color:#1d2433;background:#f4f1ea}
.dot{display:inline-block;width:14px;height:14px;border-radius:50%;margin-right:4px;vertical-align:-2px;border:1px solid rgba(0,0,0,.25)}
.g{color:#1f8a52}.o{color:#c8643b}.r{color:#c0392b}"""
# ================= INFOGRAPHIC
def bar(v,mx,color):return f'<div class="bar"><div style="width:{max(0,min(100,100*v/mx)):.1f}%;background:{color}"></div></div>'
rows=''
for i,x in enumerate(R,1):
    d=dtrend(x);arrow='▲' if d>0.8 else '▼' if d<-0.8 else '►';col='#1f8a52' if d>0.8 else '#c0392b' if d<-0.8 else '#8a93a3'
    rows+=f'''<div class="row"><div class="rk">{i}</div><div class="nm">{dots(x['colors'])}{e(x['n'])}</div><div class="c">{bar(x['ev']-44,10,'#1d2a44')}<b class="evb">{x['ev']:.1f}%</b></div><div class="wr">{x['wr']:.1f}%</div>
    <div class="sh">{x['share']:.1f}%<span style="color:{col}"> {arrow} {d:+.1f}</span></div><div class="c">{bar(x['otp'],70,'#2f8f5b')}<b>{x['otp']:.1f}</b></div><div class="c">{bar(x['otd'],70,'#c8643b')}<b>{x['otd']:.1f}</b></div><div class="swg">{x['swing']:.1f}</div></div>'''
th=''.join(f'<th><span>{e(n)}</span></th>' for n in S['top12short'])
hm=''
for x,rowv in zip(D,S['mat']):
    hm+=f'<tr><td class="hn">{dots(x["colors"])}{e(x["short"])}</td>'+''.join(f'<td style="background:{heat(v)}" class="hc">{"" if v is None else f"{v:.0f}"}</td>' for v in rowv)+f'<td class="hev"><b>{x["ev"]:.1f}</b></td></tr>'
hm+='<tr><td class="hn" style="color:#5a6475">Share of field</td>'+''.join(f'<td class="hs">{v:.1f}%</td>' for v in S['top12share'])+'<td></td></tr>'
prac=''
for x in R[:3]:
    ms=sorted([m for m in x['mu']],key=lambda m:-m['prac'])[:7]
    prac+=f'<div class="pc"><h3>{dots(x["colors"])}{e(x["n"])}</h3><div class="psub">{x["ev"]:.1f}% vs field</div>'+''.join(f'<div class="pr"><span class="pn">{e(m["name"].replace("Midrange","").strip())}</span>{bar(m["prac"],25,"#4a6fa5")}<b>{m["prac"]:.0f}%</b><i style="color:{"#1f8a52" if tag(m["wr"])=="Favored" else "#c0392b" if tag(m["wr"])=="Unfavored" else "#8a93a3"}">{"mirror" if m["mirror"] else tag(m["wr"])}</i></div>' for m in ms)+'</div>'
tiles=''
for x in R:
    wk3,bt3=mus(x)
    chips=''.join(f'<span class="chip{" star" if t["z"]>=2 else ""}"><b>{e(t["name"])}</b> <em>({t["cost"]})</em><span class="l">+{t["lift"]:.1f}{"★" if t["z"]>=2 else ""}</span></span>' for t in [t for t in x['tech'] if t['lift']>=0.8][:6])
    if not chips:chips='<span class="note">No flex cards clear +0.8</span>'
    tiles+=f'''<div class="tile"><div class="th"><span class="rk2">{rank[x['slug']]}</span><span class="tn">{dots(x['colors'])}{e(x['n'])}</span><span class="ts">{x['share']:.1f}% of field</span></div>
    <div class="stats"><div><b>{x['ev']:.1f}%</b><span>vs field</span></div><div><b>{x['wr']:.1f}%</b><span>{RAWL.lower()}</span></div><div><b class="g">{x['otp']:.1f}%</b><span>on the play</span></div><div><b class="o">{x['otd']:.1f}%</b><span>on the draw</span></div></div>
    <p class="how">{e(how(x))}</p>
    <p class="mu"><span class="lab">Struggles vs</span> {' · '.join(f'{e(m["name"])} <b class="r">{m["wr"]:.0f}%</b>' for m in wk3)}</p><p class="mu"><span class="lab">Beats</span> {' · '.join(f'{e(m["name"])} <b class="g">{m["wr"]:.0f}%</b>' for m in bt3)}</p>
    <div class="tl">Tech cards <small>(win-rate lift vs deck average; ★ = statistically solid)</small></div><div class="chips">{chips}</div></div>'''
top=R[0]
INFO=f"""<html><head><meta charset=utf-8><style>{CSS}
body{{width:1500px;padding:36px 40px}}h1{{font-size:44px;letter-spacing:-1px}}.sub{{color:#5a6475;font-size:17px;margin:6px 0 22px}}
.hero{{display:flex;gap:14px;margin-bottom:22px}}.hero div{{flex:1;background:#1d2a44;color:#fff;border-radius:12px;padding:14px 18px}}.hero b{{font-size:28px;display:block}}.hero span{{font-size:13px;opacity:.8}}
.panel{{background:#fff;border-radius:14px;padding:20px 24px;margin-bottom:22px;box-shadow:0 1px 3px rgba(0,0,0,.08)}}.panel h2{{font-size:20px;margin-bottom:4px}}.panel .d{{font-size:13px;color:#5a6475;margin-bottom:12px}}
.hd,.row{{display:grid;grid-template-columns:30px 255px 1.1fr 70px 120px 1fr 1fr 60px;gap:12px;align-items:center}}
.hd{{font-size:12px;color:#5a6475;text-transform:uppercase;letter-spacing:.5px;padding-bottom:6px;border-bottom:1px solid #e3ded2}}.row{{padding:7px 0;border-bottom:1px solid #f0ece3;font-size:15px}}.rk{{color:#8a93a3;font-weight:700}}
.c{{display:flex;align-items:center;gap:8px}}.c b{{width:46px;font-size:14px}}.c b.evb{{font-size:17px}}.bar{{flex:1;height:12px;background:#ece8de;border-radius:6px;overflow:hidden}}.bar div{{height:100%;border-radius:6px}}.wr{{color:#5a6475}}.sh{{font-size:14px}}.sh span{{font-size:12px;font-weight:700}}.swg{{font-weight:700;color:#5a6475}}
table.hmt{{border-collapse:separate;border-spacing:2px;width:100%}}.hmt th{{height:120px;font-size:12px;font-weight:600;vertical-align:bottom;padding:0}}.hmt th span{{display:block;transform:rotate(-55deg);transform-origin:left bottom;white-space:nowrap;width:20px;margin-left:30px}}
.hn{{font-size:14px;white-space:nowrap;padding-right:8px}}.hc{{text-align:center;font-size:14px;height:30px;border-radius:4px;font-weight:600}}.hev{{padding-left:10px;font-size:15px}}.hs{{text-align:center;font-size:11px;color:#5a6475}}
.pgrid{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px}}.pc h3{{font-size:17px}}.psub{{font-size:12px;color:#5a6475;margin-bottom:8px}}.pr{{display:grid;grid-template-columns:130px 1fr 36px 70px;gap:8px;align-items:center;font-size:12.5px;margin:4px 0}}.pr i{{font-style:normal;font-size:11px;font-weight:700}}.pn{{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}.tile{{background:#fff;border-radius:14px;padding:18px 20px;box-shadow:0 1px 3px rgba(0,0,0,.08)}}
.th{{display:flex;align-items:center;gap:10px;margin-bottom:10px}}.rk2{{background:#1d2a44;color:#fff;border-radius:8px;width:30px;height:30px;display:flex;align-items:center;justify-content:center;font-weight:800}}.tn{{font-size:21px;font-weight:800;flex:1}}.ts{{font-size:13px;color:#5a6475;background:#f0ece3;border-radius:20px;padding:4px 10px}}
.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:10px}}.stats div{{background:#f7f4ee;border-radius:8px;padding:8px;text-align:center}}.stats b{{font-size:20px;display:block}}.stats span{{font-size:11px;color:#5a6475}}
.how{{font-size:13px;line-height:1.4;margin-bottom:8px}}.mu{{font-size:12.5px;margin:3px 0;line-height:1.35}}.lab{{display:inline-block;width:86px;color:#5a6475;font-weight:700;font-size:11px;text-transform:uppercase}}.tl{{font-weight:800;font-size:13px;margin:10px 0 5px}}.tl small{{font-weight:400;color:#5a6475}}
.chips{{display:flex;flex-wrap:wrap;gap:5px}}.chip{{font-size:11.5px;background:#eaf4ee;border:1px solid #c5e0cf;border-radius:6px;padding:3px 7px}}.chip.star{{background:#d9efe0;border-color:#8cc9a2}}.chip em{{font-style:normal;color:#5a6475}}.chip .l{{color:#1f8a52;font-weight:800;margin-left:5px}}.note{{font-size:12px;color:#5a6475}}
.foot{{font-size:12px;color:#5a6475;line-height:1.5;margin-top:18px}}</style></head><body>
<h1>Lorcana Core Set 14 {FMT} — Which Deck to Play</h1>
<div class="sub">duels.ink community stats · {FMT} · two weeks from {F['wk'][0]} · {F['games']:,} games · variants combined · ranked by expected win rate vs the top-12 field</div>
<div class="hero"><div><b>{top['n']}</b><span>best expected win rate vs the field ({top['ev']:.1f}%)</span></div><div><b>{R[1]['n']}</b><span>#2 at {R[1]['ev']:.1f}%</span></div><div><b>{most['n']}</b><span>most played ({most['share']:.1f}%) but #{rank[most['slug']]} vs the field ({most['ev']:.1f}%)</span></div><div><b>{F['otp']:.1f}% / {100-F['otp']:.1f}%</b><span>field win rate on the play / draw</span></div></div>
<div class="panel"><h2>Deck ranking: expected win rate vs the field</h2><div class="d">Each matchup weighted by how often that opponent is played. Raw win rate shown for comparison. Share change = last 3 weeks.</div>
<div class="hd"><div>#</div><div>Deck</div><div>Win rate vs field</div><div>{RAWL}</div><div>Share (3-wk change)</div><div>WR on the play</div><div>WR on the draw</div><div>Swing</div></div>{rows}</div>
<div class="panel"><h2>Matchup grid</h2><div class="d">Row deck's win rate against the column deck (green = favored, red = unfavored; blank = under the minimum games). Last column is the row's expected win rate vs the field.</div>
<table class="hmt"><tr><th></th>{th}<th></th></tr>{hm}</table></div>
<div class="panel"><h2>Practice plan: where to spend your time</h2><div class="d">Share of the opponent × how far the matchup is below 60% win rate. Top three decks shown.</div><div class="pgrid">{prac}</div></div>
<div class="grid">{tiles}</div>
<div class="foot">Expected win rate excludes the mirror and decks outside the top 12. Matchup win rates are ±3–7 points. Tech cards: flex cards ranked by win rate with the card minus the deck average, across all opponents; no mirror/opponent-specific card data exists. Play/draw rates are game-level and derived from the matchup table; in BO3 the previous loser usually chooses. The second week was still in progress when pulled. Source: duels.ink</div></body></html>"""
open(f'info_{Q}.html','w').write(INFO)
# ================= SLIDES (phone-size 1080x1350 cards)
SC="""*{box-sizing:border-box;margin:0;padding:0}body{background:#05070d;font-family:'Helvetica Neue',Arial,sans-serif;color:#eef2f8}
.sl{width:1080px;height:1350px;padding:64px 60px;margin-bottom:20px;position:relative;overflow:hidden;background:radial-gradient(900px 600px at 0% 0%,#123a33 0%,transparent 60%),radial-gradient(800px 700px at 100% 100%,#3a1c22 0%,transparent 60%),#0b1020}
.k{font-size:24px;letter-spacing:3px;text-transform:uppercase;color:#7cf0c0;font-weight:700}h1{font-size:60px;letter-spacing:-1.5px;line-height:1.05;margin:10px 0 8px}.s{font-size:24px;color:#9aa6ba}
.dot{display:inline-block;width:22px;height:22px;border-radius:50%;margin-right:5px;vertical-align:-2px;border:2px solid #0006}
.ft{position:absolute;left:60px;right:60px;bottom:40px;font-size:20px;color:#7d889c;display:flex;justify-content:space-between}
.rr{display:grid;grid-template-columns:44px 1fr 150px;gap:16px;align-items:center;padding:13px 0;border-bottom:1px solid #ffffff14}
.rr .n{font-size:30px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.rr .i{font-size:26px;color:#7d889c;font-weight:700}
.rr .v{text-align:right;font-size:36px;font-weight:800}.rr .sd{font-size:20px;color:#9aa6ba;margin-top:4px}.rr .sd b{color:#7cf0c0}.rr .sd em{font-style:normal;color:#ff8f7a;font-weight:700}
.rr.top .v{color:#7cf0c0}.bar{height:8px;background:#ffffff12;border-radius:4px;margin-top:8px;overflow:hidden}.bar div{height:100%;background:#7cf0c0;border-radius:4px}
table{border-collapse:separate;border-spacing:3px;margin-top:20px}th{height:190px;vertical-align:bottom;padding:0;font-size:21px;font-weight:600;color:#cfd6e2}th span{display:block;transform:rotate(-60deg);transform-origin:left bottom;white-space:nowrap;width:26px;margin-left:26px;font-size:19px}
td.hn{font-size:21px;white-space:nowrap;padding-right:6px;max-width:190px;overflow:hidden;text-overflow:ellipsis}td.hc{width:52px;min-width:52px;height:60px;text-align:center;font-size:22px;font-weight:700;border-radius:8px;color:#17202e}td.ev{font-size:24px;font-weight:800;color:#7cf0c0;padding-left:8px}
.lg{display:flex;gap:18px;font-size:20px;color:#9aa6ba;margin-top:14px}.lg i{display:inline-block;width:20px;height:20px;border-radius:5px;vertical-align:-3px;margin-right:6px}
.pc{background:#ffffff0d;border:1px solid #ffffff1a;border-radius:22px;padding:20px 26px;margin-top:22px}.pc h3{font-size:30px;display:flex;justify-content:space-between;align-items:center}.pc h3 small{font-size:22px;color:#7cf0c0}
.pr{display:grid;grid-template-columns:1fr 210px 70px 150px;gap:14px;align-items:center;font-size:23px;padding:8px 0;border-top:1px solid #ffffff10}.pr .bar{margin:0;height:14px}.pr .bar div{background:#8fb4ff}.pr b{text-align:right}.pr i{font-style:normal;font-size:20px;font-weight:700;text-align:right}"""
def sdots(c):return ''.join(f'<i class="dot" style="background:{INK[x]}"></i>' for x in c)
mx=max(x['ev'] for x in R);mn=min(x['ev'] for x in R)
s1=''.join(f'<div class="rr{" top" if i==1 else ""}"><div class="i">{i}</div><div><div class="n">{sdots(x["colors"])}{e(x["n"])}</div><div class="sd">OTP <b>{x["otp"]:.0f}</b> · OTD <em>{x["otd"]:.0f}</em> · {x["share"]:.1f}% of field</div></div><div><div class="v">{x["ev"]:.1f}%</div><div class="bar"><div style="width:{20+80*(x["ev"]-mn)/max(.1,mx-mn):.0f}%"></div></div></div></div>' for i,x in enumerate(R[:12],1))
th2=''.join(f'<th><span>{e(n)}</span></th>' for n in S['top12short'])
s2=''.join(f'<tr><td class="hn">{sdots(x["colors"])}{e(x["short"])}</td>'+''.join(f'<td class="hc" style="background:{heat(v) if v is not None else "#ffffff10"}">{"" if v is None else f"{v:.0f}"}</td>' for v in rowv)+f'<td class="ev">{x["ev"]:.0f}</td></tr>' for x,rowv in zip(D,S['mat']))
def pcol(m):
    t=tag(m['wr']);return ('#9aa6ba','mirror') if m['mirror'] else (('#7cf0c0' if t=='Favored' else '#ff8f7a' if t=='Unfavored' else '#ffd479'),t)
s3=''
for x in R[:3]:
    ms=sorted(x['mu'],key=lambda m:-m['prac'])[:5]
    s3+=f'<div class="pc"><h3><span>{sdots(x["colors"])}{e(x["n"])}</span><small>{x["ev"]:.1f}% vs field</small></h3>'+''.join(f'<div class="pr"><span>{e(m["name"])}</span><div class="bar"><div style="width:{min(100,100*m["prac"]/25):.0f}%"></div></div><b>{m["prac"]:.0f}%</b><i style="color:{pcol(m)[0]}">{pcol(m)[1]}</i></div>' for m in ms)+'</div>'
ft=f'<div class="ft"><span>duels.ink · {F["games"]:,} games · from {F["wk"][0]}</span><span>oboeman123.github.io/lorcana-meta</span></div>'
SLIDES=f"""<html><head><meta charset=utf-8><style>{SC}</style></head><body>
<div class="sl" id="s1"><div class="k">Core Set 14 · {FMT} · 1/3</div><h1>Which deck to play</h1><div class="s">Expected win rate vs the field · on the play / on the draw</div><div style="margin-top:26px">{s1}</div>{ft}</div>
<div class="sl" id="s2"><div class="k">Core Set 14 · {FMT} · 2/3</div><h1>Matchup grid</h1><div class="s">Row deck's win rate vs the column deck · last column = vs field</div><table><tr><th></th>{th2}<th></th></tr>{s2}</table>
<div class="lg"><span><i style="background:{heat(60)}"></i>favored</span><span><i style="background:{heat(50)}"></i>even</span><span><i style="background:{heat(40)}"></i>unfavored</span><span><i style="background:#ffffff10"></i>too few games</span></div>{ft}</div>
<div class="sl" id="s3"><div class="k">Core Set 14 · {FMT} · 3/3</div><h1>Practice plan</h1><div class="s">Share of your practice time per matchup, top 3 decks</div>{s3}{ft}</div>
</body></html>"""
open(f'slides_{Q}.html','w').write(SLIDES)
# ================= PDF
PCSS=CSS+"""
.vis{display:none}
@media screen{body.vm .vis{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:8px;margin-top:8px}body.vm .dl table{display:none}body.vm .dgrid{grid-template-columns:1fr!important}
.vis a{position:relative;display:block}.vis img{width:100%;aspect-ratio:5/7;border-radius:7px;display:block;background:#e5e0d3}.vis .ph{aspect-ratio:5/7;background:#e5e0d3;border-radius:7px;font:11px sans-serif;padding:6px;color:#333}.vis .cn{position:absolute;right:4px;bottom:4px;background:#1d2a44;color:#fff;font:700 12px sans-serif;padding:2px 7px;border-radius:10px}}
@media print{.vis{display:none!important}}

@page{size:Letter;margin:0.55in}body{background:#fff;font-size:10.5pt;line-height:1.35}h1{font-size:20pt;margin-bottom:3pt}.sub{color:#5a6475;margin-bottom:10pt;font-size:9.5pt}
h2{font-size:15pt;margin:0 0 7pt;display:flex;align-items:center;gap:6pt;border-bottom:2px solid #1d2a44;padding-bottom:4pt}h3{font-size:9.5pt;text-transform:uppercase;letter-spacing:.5px;color:#1d2a44;margin:8pt 0 3pt}section{page-break-before:always}.first{page-break-before:auto}
table{width:100%;border-collapse:collapse;font-size:9.5pt;margin:3pt 0}th{text-align:left;font-size:8.5pt;color:#5a6475;border-bottom:1px solid #ccc;padding:2.5pt}td{padding:2.5pt;border-bottom:1px solid #eee}
.rk2{background:#1d2a44;color:#fff;border-radius:5pt;width:22pt;height:22pt;display:inline-flex;align-items:center;justify-content:center;font-size:12pt}
.stats{display:flex;gap:6pt}.stats div{flex:1;background:#f4f1ea;border-radius:5pt;padding:5pt;text-align:center}.stats b{font-size:13pt;display:block}.stats span{font-size:7.5pt;color:#5a6475}
.two{display:flex;gap:20pt}.two>div{flex:1}ul{margin-left:15pt}.hand{font-weight:600}.why{color:#444;font-size:9.5pt}.note{font-size:9pt;color:#555;font-style:italic}
ul.m li{margin:1.5pt 0;font-size:9pt;line-height:1.3}.hmp td,.hmp th{padding:2pt;font-size:8.5pt;text-align:center}.hmp td.l{text-align:left;white-space:nowrap}.hmp th{height:70pt;vertical-align:bottom}.hmp th div{transform:rotate(-55deg);transform-origin:left bottom;white-space:nowrap;width:12pt;margin-left:12pt;font-size:8pt}
.deck{font-size:9.5pt;line-height:1.28}.deck table{font-size:8.5pt}.deck td{padding:1.4pt 2.5pt}.deck h3{margin:6pt 0 2pt}.deck p{margin:0}.plan table{font-size:8.2pt}.plan td{padding:1.1pt 2.5pt}.plan h3{margin-top:6pt!important}.plan ul.m li{font-size:8.5pt}.pb{width:100%;height:6pt;background:#ece8de;border-radius:3pt}.pb div{height:6pt;border-radius:3pt;background:#4a6fa5}.fav{color:#1f8a52;font-weight:700}.unf{color:#c0392b;font-weight:700}
h2.dh{display:block}.dgrid{display:grid;grid-template-columns:1fr 1fr;gap:12pt 18pt}.dl h3{margin:0 0 2pt;font-size:11pt;text-transform:none;letter-spacing:0}.dl .meta{font-size:7.5pt;color:#555;margin-bottom:3pt;line-height:1.25}.dl table{font-size:7.6pt;margin:0}.dl th{font-size:7pt;padding:1pt 2pt}.dl td{padding:.6pt 2pt}.dl td.q{font-weight:700;width:14pt}.dl td.c{width:22pt;color:#555}.dl td.ty{color:#888;width:30pt}.t{color:#666}section.decks{page-break-before:always}.dl{break-inside:avoid}
"""
ABBR={'character':'Char','action':'Action','item':'Item','location':'Loc','song':'Song'}
ov=''.join(f'<tr><td>{rank[x["slug"]]}</td><td>{dots(x["colors"])}{e(x["n"])}</td><td><b>{x["ev"]:.1f}%</b></td><td>{x["wr"]:.1f}%</td><td>{x["share"]:.1f}%</td><td>{dtrend(x):+.1f}</td><td>{x["otp"]:.1f}%</td><td>{x["otd"]:.1f}%</td><td>{x["swing"]:.1f}</td></tr>' for x in R)
hmh=''.join(f'<th><div>{e(n)}</div></th>' for n in S['top12short'])
hmb=''
for x,rowv in zip(D,S['mat']):
    hmb+=f'<tr><td class="l">{dots(x["colors"])}{e(x["short"])}</td>'+''.join(f'<td style="background:{heat(v)}">{"" if v is None else f"{v:.0f}"}</td>' for v in rowv)+f'<td><b>{x["ev"]:.1f}</b></td></tr>'
hmb+='<tr><td class="l" style="color:#5a6475">Share of field</td>'+''.join(f'<td style="color:#5a6475;font-size:7.5pt">{v:.1f}%</td>' for v in S['top12share'])+'<td></td></tr>'
tr_rows=''
ws=wk[-6:]
for x in R:
    tr_rows+=f'<tr><td>{e(x["short"])}</td>'+''.join(f'<td>{x["trend"][w]:.1f}%</td>' for w in ws)+'</tr>'
trh=''.join(f'<th>{w[5:]}</th>' for w in ws)
def pract(x,lim=99):
    ms=sorted(x['mu'],key=lambda m:-m['prac'])[:lim]
    r=''.join(f'<tr><td>{e(m["name"])}</td><td>{m["share"]:.1f}%</td><td>{"—" if m["wr"] is None else f"{m["wr"]:.0f}%"}</td><td>{"—" if m["otp"] is None else f"{m["otp"]:.0f} / {m["otd"]:.0f}"}</td><td class="{"fav" if tag(m["wr"])=="Favored" else "unf" if tag(m["wr"])=="Unfavored" else ""}">{"Mirror" if m["mirror"] else tag(m["wr"])}</td><td style="width:90pt"><div class="pb"><div style="width:{min(100,m["prac"]*4):.0f}%"></div></div></td><td><b>{m["prac"]:.0f}%</b> ({m["prac"]/10:.1f} h)</td></tr>' for m in ms)
    return f'<table><tr><th>Opponent</th><th>Share</th><th>WR</th><th>Play / draw</th><th>Status</th><th></th><th>Practice time (of 10 h)</th></tr>{r}</table>'
plan=''.join(f'<h3 style="font-size:11pt;margin-top:12pt">{dots(x["colors"])}{e(x["n"])} — {x["ev"]:.1f}% vs field ({x["share"]:.1f}% of field)</h3>{pract(x,9)}' for x in R[:3])
pages=f'''<section class="first"><h1>Lorcana Core Set 14 {FMT} — Deck Selection &amp; Practice Notes</h1><div class="sub">duels.ink community stats · two weeks from {F['wk'][0]} · {F['games']:,} games · variants combined</div>
<h2>Deck ranking</h2><table><tr><th>#</th><th>Deck</th><th>Win rate vs field</th><th>{RAWL}</th><th>Share</th><th>3-wk change</th><th>On play</th><th>On draw</th><th>Swing</th></tr>{ov}</table>
<h3>Takeaways</h3><ul class="m">{"".join("<li>"+e(t)+"</li>" for t in TK)}</ul><h3>Method and caveats</h3><ul class="m">{"".join("<li>"+e(t)+"</li>" for t in METHOD)}</ul></section>
<section><h2>Matchup grid</h2><div class="sub">Row deck's win rate vs the column deck. Green = favored, red = unfavored; blank = too few games. Last column: expected win rate vs the field.</div>
<table class="hmp"><tr><th></th>{hmh}<th><div>vs field</div></th></tr>{hmb}</table>
<h2 style="margin-top:14pt">Weekly share of decks played</h2><table><tr><th>Deck</th>{trh}</tr>{tr_rows}</table><div class="note">Columns are the week starting that date; the last week was in progress.</div></section>
<section class="plan"><h2>Practice plan</h2><div class="sub">Time is split by the opponent's share × how far the matchup is below 60%, for the top three decks by expected win rate. Based on 10 hours of practice.</div>{plan}
<h3>Practice efficiently</h3><ul class="m"><li>Start with the biggest slices: drill the matchups that are both common and unfavored or close; skip hours on matchups you already win by 8+ points.</li><li>Run each matchup both on the play and on the draw. Use the play/draw column to see where the seat matters most (in BO3, choose to play first when the gap is large).</li><li>Rehearse the opening hands and mulligans from the per-deck pages until they are automatic.</li><li>Re-pull the data right before the event; the field is still moving.</li></ul></section>'''
for x in R:
    wk3,bt3=mus(x)
    weak=''.join(f'<li>{e(m["name"])} — {m["wr"]:.0f}% ({m["n"]:,} games)</li>' for m in wk3);beat=''.join(f'<li>{e(m["name"])} — {m["wr"]:.0f}% ({m["n"]:,} games)</li>' for m in bt3)
    tt=[t for t in x['tech'] if t['lift']>=0.3][:5]
    tr=''.join(f'<tr><td>{"★ " if t["z"]>=2 else ""}{e(t["name"])}</td><td>{t["cost"]}</td><td>{t["incl"]:.1f}%</td><td>{t["wr"]:.1f}%</td><td class="g">+{t["lift"]:.1f}</td><td>{t["g"]:,}</td></tr>' for t in tt)
    cut=[t for t in x['tech'] if t['lift']<=-2 and t['z']<=-1][-2:]
    note=f'<div class="note">Weak flex cards: {", ".join(e(t["name"])+f" ({t["lift"]:+.1f})" for t in cut)}.</div>' if cut else ''
    if len([t for t in x['tech'] if t['lift']>=0.8])<3:note+='<div class="note">Few flex cards clear +0.8, so the list is largely fixed.</div>'
    pages+=f'''<section class="deck"><h2><span class="rk2">{rank[x['slug']]}</span>{dots(x['colors'])}{e(x['n'])}</h2>
    <div class="stats"><div><b>{x['ev']:.1f}%</b><span>vs field</span></div><div><b>{x['share']:.1f}%</b><span>share of field</span></div><div><b>{x['wr']:.1f}%</b><span>{RAWL.lower()}</span></div><div><b>{x['otp']:.1f}%</b><span>on the play</span></div><div><b>{x['otd']:.1f}%</b><span>on the draw</span></div></div>
    <h3>How it wins</h3><p>{e(how(x))}</p>
    <div class="two"><div><h3>Weakness (its win rate vs)</h3><ul>{weak}</ul></div><div><h3>Strong against</h3><ul>{beat}</ul></div></div>
    <h3>Best opening on the play</h3><p class="hand">{handtxt(x['play'])}</p><p class="why">{e(x['play']['why'])}</p>
    <h3>Best opening on the draw</h3><p class="hand">{handtxt(x['draw'])}</p><p class="why">{e(x['draw']['why'])}</p>
    <h3>Tech cards</h3><table><tr><th>Card</th><th>Cost</th><th>In lists</th><th>WR with</th><th>Lift</th><th>Games</th></tr>{tr}</table>{note}
    <h3>Matchup guide &amp; practice time</h3>{pract(x)}</section>'''
blocks=[]
for x in R:
    rowsd=''.join(f'<tr><td class="q">{r["n"]}</td><td class="c">{r["cost"] if r["cost"]<99 else "?"}</td><td>{e(r["n"] if False else r.get("n_name",""))}</td></tr>' for r in [])
    body='';vis=''
    byt=collections.Counter()
    for r in x['dl']:
        byt[r['type']]+=r['cnt']
        im=IMG.get(r['id'])
        vis+=(f'<a href="{im[1]}" target="_blank" title="{e(r["name"])}"><img loading="lazy" src="{im[0]}" alt="{e(r["name"])}"><span class="cn">×{r["cnt"]}</span></a>' if im else f'<a class="ph"><span>{e(r["name"])}</span><span class="cn">×{r["cnt"]}</span></a>')
        body+=f'<tr><td class="q">{r["cnt"]}</td><td class="c">{r["cost"] if r["cost"]<99 else "?"}</td><td>{e(r["name"])}{(" – <span class=t>"+e(r["t"])+"</span>") if r["t"] else ""}</td><td class="ty">{ABBR.get(r["type"],r["type"])}</td></tr>'
    summ=' · '.join(f'{v} {k}s' for k,v in byt.most_common() if k!='?')
    blocks.append(f'<div class="dl"><h3>{dots(x["colors"])}{e(x["n"])}</h3><div class="meta">{sum(r["cnt"] for r in x["dl"])} cards · {len(x["dl"])} different · {summ}<br>Most common list: {x["main"]["n"]:,} of {x["main"]["tot"]:,} sampled lists ({100*x["main"]["n"]/x["main"]["tot"]:.0f}%)</div><table><tr><th>#</th><th>Cost</th><th>Card</th><th>Type</th></tr>{body}</table><div class="vis">{vis}</div></div>')
dk=''
for k in range(0,len(blocks),4):dk+='<section class="decks"><h2 class="dh">Core decklists</h2><div class="dgrid">'+''.join(blocks[k:k+4])+'</div></section>'
open(f'notes_{Q}.html','w').write(f'<html><head><meta charset=utf-8><style>{PCSS}</style></head><body>{pages}{dk}</body></html>')
print('ok',Q)

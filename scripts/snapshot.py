"""Save a compact daily snapshot from work/data_*.json into data/snapshots/DATE.json (run with cwd=work)."""
import json,sys,datetime,os
out=sys.argv[1];os.makedirs(out,exist_ok=True)
wj=json.load(open('weeks.json'));snap=dict(date=wj['fetched'],weeks=wj['pair'])
for q in ('bo1','bo3'):
    d=json.load(open(f'data_{q}.json'))
    snap[q]=dict(games=d['field']['games'],otp=d['field']['otp'],top12=d['top12short'],top12share=d['top12share'],
      decks=[dict(slug=x['slug'],n=x['n'],short=x['short'],share=x['share'],wr=x['wr'],ev=x['ev'],otp=x['otp'],otd=x['otd'],
                  tech=[[t['name'],round(t['lift'],2),round(t['z'],2)] for t in x['tech'][:8]]) for x in d['decks']],
      mat=d['mat'])
json.dump(snap,open(f"{out}/{snap['date']}.json",'w'),separators=(',',':'))
print('snapshot',snap['date'])

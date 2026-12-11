"""Resolve card images via the Lorcast API (https://api.lorcast.com/v0). cwd=work. Usage: lorcast.py CACHE_JSON
Only fetches cards not yet in the cache; writes work/cardimg.json = {id: [small_url, normal_url]}."""
import json,sys,os,re,subprocess,time
cache_path=sys.argv[1]
cache=json.load(open(cache_path)) if os.path.exists(cache_path) else {}
ids=set()
for q in ('bo1','bo3'):
    for d in json.load(open(f'data_{q}.json'))['decks']:
        for r in d['dl']:ids.add(r['id'])
for a in json.load(open('m_bo1.json'))['profiles'][:0]:pass
need=sorted(i for i in ids if re.fullmatch(r'\d+-\d+',i) and i not in cache)
print('lorcast: need',len(need),'cached',len(cache),file=sys.stderr)
def get(url):
    for t in range(4):
        r=subprocess.run(['curl','-sS','--max-time','30','-A','lorcana-prep (personal deck tool)','-w','\n%{http_code}',url],capture_output=True,text=True)
        body,_,code=r.stdout.rpartition('\n')
        if code=='200':return json.loads(body)
        if code=='404':return None
        time.sleep(2*(t+1))
    return None
fail=0
for i in need:
    s,n=i.split('-')
    j=get(f'https://api.lorcast.com/v0/cards/{s}/{n}')
    if j and j.get('image_uris',{}).get('digital'):
        u=j['image_uris']['digital'];cache[i]=[u['small'],u['normal'],j.get('name','')+(' - '+j['version'] if j.get('version') else '')]
    else:fail+=1
    time.sleep(0.12)
json.dump(cache,open(cache_path,'w'),separators=(',',':'))
json.dump({i:cache[i] for i in ids if i in cache},open('cardimg.json','w'),separators=(',',':'))
print('lorcast: ok',len(cache),'failed',fail,file=sys.stderr)

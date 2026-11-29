# Merge subagent web-lookup results, re-verifying every claim ourselves before accepting it.
import json,glob,re,os,sys,concurrent.futures as cf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import enrich as e
D=json.load(open('data.json'));OUT=os.path.expanduser('~/Desktop/Telangana_Education_Map/web_lookup/output')
claims=[]
for f in sorted(glob.glob(OUT+'/chunk_*.json')):
    try: claims+=json.load(open(f))
    except Exception as ex: print('bad file',f,ex)
print('claims',len(claims))
def check(c):
    i=c.get('id')
    if i in (2400,691) or not isinstance(i,int) or i>=len(D) or D[i]['name']!=c.get('name'): return None
    res={'i':i,'website':c.get('website')}
    src=c.get('source_url') or ''
    page=e.get(src,e.BR,12).lower() if src.startswith('http') else ''
    em=(c.get('email') or '').strip().lower()
    if em and e.EM.fullmatch(em) and em in page and e.mx(em.split('@')[1]): res['vemail']=em;res['vsrc']='official website: '+src
    ph=re.sub(r'\D','',c.get('phone') or '')[-10:]
    if ph and re.fullmatch(r'[6-9]\d{9}|\d{10}',ph) and ph in re.sub(r'\D','',page): res['vphone']=(c.get('phone') or '').strip()
    return res
ok=e_n=p_n=0
with cf.ThreadPoolExecutor(10) as ex:
    for r in ex.map(check,claims):
        if not r: continue
        d=D[r['i']]
        if r.get('website') and not d['website']: d['website']=r['website']
        if 'vemail' in r and 'vemail' not in d: d['vemail'],d['vsrc']=r['vemail'],r['vsrc'];e_n+=1
        if 'vphone' in r and 'vphone' not in d: d['vphone']=r['vphone'];p_n+=1
BADROLE=re.compile(r'^(careers?|jobs?|hr|accounts?|recruit\w*|webmaster|noreply|no-reply)@')
BADNAME=('PRRM ENGINEERING COLLEGE',)  # got another body's address
dropped=0
for d in D:
    em=d.get('vemail','')
    if em and (BADROLE.match(em) or any(b in d['name'] for b in BADNAME) or em.startswith('aeb@staff.')):
        for k in('vemail','vsrc'): d.pop(k,None); dropped+=1
print('dropped low-quality',dropped//2)
json.dump(D,open('data_enriched.json','w'),separators=(',',':'))
print('new verified emails',e_n,'new verified phones',p_n,'| totals: emails',sum('vemail' in d for d in D),'phones',sum('vphone' in d for d in D))

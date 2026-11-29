# Match government directory records (NCTE, OU autonomous list, CBSE affiliation directory) to map rows that lack
# a direct email, then read emails from the CBSE school's own website. Output: gov_found.jsonl (idx, email, src, kind).
import json,os,re,sys,collections,urllib.parse as u,concurrent.futures as cf
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,H)
import apply_emails as A, enrich as e
D=json.load(open(H+'/data_enriched.json'))
def index(recs):
    byk=collections.defaultdict(list)
    for r in recs:
        m=dict(n=A.norm(r['name']),k=A.key(r['name']),d=r['d'],email=r.get('email',''),src=r['src'],raw=r['name'],kd=A.kind(r['name']),addr=(r.get('addr') or r.get('place') or '').lower(),web=r.get('website',''))
        for w in m['k']: byk[w].append(m)
    return byk
gov=[json.loads(l) for l in open(H+'/web_lookup/gov.jsonl')]
gov=[dict(g,d=A.dist_of(g['place'].split()[-1]) if g['place'] else None) for g in gov if not g['name'].startswith('NAAC') and 'Anwar' not in g['name']]
cbse=[dict(c,d=A.dist_of(c['district']),src='https://saras.cbse.gov.in/SARAS/AffiliatedList/AfflicationDetails/'+c['aff']) for c in json.load(open(H+'/web_lookup/cbse.json'))]
G,C=index(gov),index(cbse)
BAD=re.compile(r'example|sentry|wixpress|\.(png|jpe?g|gif|webp|svg)$|^(careers?|jobs?|hr|recruit\w*|webmaster|noreply|no-reply|privacy)@|domain\.com|yourname|email\.com$')
def site_email(web):
    w=web.strip().replace('http:t','http://t').replace('http:w','http://w')
    if not w: return None
    if not w.startswith('http'): w='http://'+w
    host=u.urlparse(w).netloc.lower().removeprefix('www.')
    t=e.get(w,e.BR,12)
    for l in re.findall(r'href=["\']([^"\']*contact[^"\']*)',t,re.I)[:2]: t+=e.get(u.urljoin(w,l),e.BR,12)
    ems=[x.lower().strip('.') for x in e.EM.findall(re.sub(r'<(script|style)[^>]*>.*?</\1>','',t,flags=re.S))+re.findall(r'mailto:([^"\'?]+)',t)]
    ems=[x for x in dict.fromkeys(ems) if not BAD.search(x)]
    own=[x for x in ems if host and host.split('.')[0] in x.split('@')[1]]
    pick=(own or ems or [None])[0]
    return (pick,w) if pick else None
def one(i):
    d=D[i]
    m=A.manabadi(d,G)
    if m and m['email']: return dict(idx=i,email=m['email'],src=m['src']+' (listed as "'+m['raw']+'")',kind='Institution (government directory)')
    m=A.manabadi(d,C) if A.school(d) else None
    if m and m['web']:
        r=site_email(m['web'])
        if r: return dict(idx=i,email=r[0],src=r[1]+' (school site; CBSE affiliation '+m['src'].rsplit('/',1)[1]+')',kind='Institution (official website)')
    return None
if __name__=='__main__':
    todo=[i for i,d in enumerate(D) if not (d.get('email_kind') or '').startswith('Institution')]
    print('todo',len(todo),flush=True)
    with open(H+'/web_lookup/gov_found.jsonl','w') as f, cf.ThreadPoolExecutor(6) as ex:
        n=0
        for r in ex.map(one,todo):
            if r: f.write(json.dumps(r)+'\n');f.flush();n+=1
    print('found',n)

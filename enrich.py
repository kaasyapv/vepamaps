# Free enrichment: Wikimedia Commons photos (name-matched), official-site contacts, MX/format checks.
import json,re,sys,urllib.request,urllib.parse as u,concurrent.futures as cf,html
UA={'User-Agent':'telangana-edu-map/0.1 (educational map project)'}
BR={'User-Agent':'Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
GEN=set('school college high junior public model government govt the of and institute university degree pg engineering technology campus block residential primary secondary english medium girls boys women mens training centre center academy education educational foundation international national department sciences science arts commerce'.split())
def get(url,h=UA,t=10):
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers=h),timeout=t) as r: return r.read(600000).decode('utf-8','ignore')
    except Exception: return ''
def toks(s): return {w for w in re.findall(r'[a-z]{4,}',s.lower()) if w not in GEN}
def photo(d):
    q=u.urlencode({'action':'query','list':'geosearch','gscoord':f"{d['lat']}|{d['lon']}",'gsradius':150,'gsnamespace':6,'gslimit':15,'format':'json'})
    try: r=json.loads(get('https://commons.wikimedia.org/w/api.php?'+q) or '{}')['query']['geosearch']
    except Exception: return None
    nt=toks(d['name'])
    for f in r:
        t=f['title'][5:]
        if f['title'].lower().endswith(('.jpg','.jpeg','.png')) and nt&toks(t):
            return 'https://commons.wikimedia.org/wiki/Special:FilePath/'+u.quote(t)+'?width=400','Wikimedia Commons: '+t
    return None
MX={}
def mx(dom):
    if dom not in MX:
        try: MX[dom]=bool(json.loads(get('https://dns.google/resolve?name=%s&type=MX'%dom,t=8) or '{}').get('Answer'))
        except Exception: MX[dom]=False
    return MX[dom]
EM=re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
PH=re.compile(r'(?<!\d)(?:\+91[\s-]?|0)?([6-9]\d{9})(?!\d)|(?<!\d)(0\d{2,4}[\s-]?\d{6,8})(?!\d)')
def site(d):
    w=d['website']; w=w if w.startswith('http') else 'http://'+w
    pages=[w];txt=get(w,BR);img=''
    m=re.search(r'property=["\']og:image["\'][^>]*content=["\']([^"\']+)',txt) or re.search(r'content=["\']([^"\']+)["\'][^>]*property=["\']og:image',txt)
    if m: img=u.urljoin(w,html.unescape(m.group(1)))
    for l in re.findall(r'href=["\']([^"\']*contact[^"\']*)',txt,re.I)[:2]: txt+=get(u.urljoin(w,l),BR)
    em={e.lower() for e in EM.findall(txt) if not e.lower().endswith(('.png','.jpg','.gif','.webp','.svg'))and not re.search(r'sentry|wixpress|example|domain\.com|yourname',e.lower())}
    em={e for e in em if mx(e.split('@')[1])}
    ph={(a or b).replace(' ','').replace('-','') for a,b in PH.findall(re.sub(r'<[^>]+>',' ',txt))}
    return img,sorted(em)[:1],sorted(ph)[:1],w
def one(d):
    o={}
    p=photo(d)
    if p: o['photo'],o['photo_src']=p
    if d['website']:
        img,em,ph,w=site(d)
        if em: o['vemail'],o['vsrc']=em[0],'official website: '+w
        if ph: o['vphone']=ph[0]
        if img and 'photo' not in o: o['photo'],o['photo_src']=img,'official website: '+w
    if d['email'] and 'vemail' not in o and EM.fullmatch(d['email'].split(';')[0].strip()) and mx(d['email'].split(';')[0].strip().split('@')[1]): o['vemail'],o['vsrc']=d['email'].split(';')[0].strip(),'OpenStreetMap listing, domain accepts mail'
    if d['phone'] and 'vphone' not in o:
        m=PH.search(d['phone'])
        if m: o['vphone']=(m.group(1) or m.group(2)).replace(' ','').replace('-',''); o.setdefault('vsrc','OpenStreetMap listing, number format valid')
    return o
if __name__=='__main__':
    D=json.load(open('data.json'));done=0
    with cf.ThreadPoolExecutor(10) as ex:
        for d,o in zip(D,ex.map(one,D)):
            d.update(o);done+=1
            if done%200==0: print(done,flush=True)
    json.dump(D,open('data_enriched.json','w'),separators=(',',':'))
    print('photos',sum('photo' in d for d in D),'vemail',sum('vemail' in d for d in D),'vphone',sum('vphone' in d for d in D))

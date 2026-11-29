# Polite crawl of manabadi.co.in college listings (/C/<id>/, allowed by robots.txt) -> manabadi.jsonl
import re,html,json,os,sys,time,urllib.request,concurrent.futures as cf
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'manabadi.jsonl')
UA={'User-Agent':'Mozilla/5.0 (Macintosh) telangana-edu-map/0.1 (educational map project)'}
def get(i,P):
    for a in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(f'https://www.manabadi.co.in/{P}/{i}/x',headers=UA),timeout=20) as r: return r.read().decode('utf-8','ignore')
        except Exception as x:
            if getattr(x,'code',0) in (404,500): return ''  # missing ids answer 500
            time.sleep(5*(a+1))
    return ''
def f(x,k,stop): m=re.search(re.escape(k)+r'\s*:\s*(.*?)\s*(?:'+stop+')',x); return m.group(1).strip() if m else ''
def one(a):
    P,i=a;t=get(i,P);time.sleep(0.3)
    x=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub(r'<(script|style).*?</\1>','',t,flags=re.S))))
    if 'Email ID' not in x: return None
    n=re.search(r'<title>\s*(.*?)\s*</title>',t,re.S)
    a=re.search(r'Address (.*?) Land Mark',x)
    return dict(id=f'{P}{i}',name=html.unescape(n.group(1)).split('|')[0].strip() if n else '',address=a.group(1) if a else '',
        mobile=f(x,'Mobile No.','Email ID'),phone=f(x,'Phone No.1','Phone No.2'),email=f(x,'Email ID','Website'),
        website=f(x,'Website','(?:College )?Overview'),ctype=f(x,'Type of College','Estd') or f(x,'Type of School','Board|Medium|Estd'))
if __name__=='__main__':
    P,lo,hi=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    done={json.loads(l)['id'] for l in open(OUT)} if os.path.exists(OUT) else set()
    with open(OUT,'a') as fo, cf.ThreadPoolExecutor(3) as ex:
        for n,r in enumerate(ex.map(one,[(P,i) for i in range(lo,hi) if f'{P}{i}' not in done])):
            if r: fo.write(json.dumps(r)+'\n');fo.flush()
            if n%500==0: print(n,flush=True)

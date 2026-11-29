# Government directories with institution-level emails -> gov.jsonl  (name, place, email, phone, src)
# NCTE Telangana list (teacher-education colleges), OU autonomous-colleges PDF.
import re,html,json,os,sys,time,subprocess,urllib.request
H=os.path.dirname(os.path.abspath(__file__));OUT=H+'/gov.jsonl'
UA={'User-Agent':'Mozilla/5.0 (Macintosh) telangana-edu-map/0.1 (educational map project)'}
EM=re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
def get(u,raw=False):
    b=subprocess.run(['curl','-sL','-m','60','-A',UA['User-Agent'],u],capture_output=True).stdout  # curl: system CA store (ncte chain fails in python)
    return b if raw else b.decode('utf-8','ignore')
def txt(s): return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' | ',s)))
def ncte():
    out=[];p=1
    while True:
        u=f'https://web.ncte.gov.in/page-regional-committee-institution-lists/33/telangana?page={p}'
        t=get(u);rows=re.findall(r'\(Institute ID : NCTE\d+\)',t)
        if not rows: break
        for nm,blk in re.findall(r'<b><i>(.*?)</i></b>(.*?)(?=<b><i>|$)',t,re.S):
            x=txt(blk);e=re.search(r'Email ID:\s*\|\s*([^|\s]+@[^|\s]+)',x)
            if e:
                c=re.search(r'City\s*\|\s*:\s*([^,|]*)',x);v=re.search(r'Village/ Town\s*\|\s*:\s*([^,|]*)',x);ph=re.search(r'Contact No:\s*\|\s*([^|]*)',x)
                out.append(dict(name=html.unescape(nm).strip(),place=' '.join(filter(None,[(v.group(1) if v else '').strip(),(c.group(1) if c else '').strip()])),email=e.group(1).strip().lower(),phone=(ph.group(1) if ph else '').strip(),src=u,body='NCTE'))
        print('ncte page',p,len(out),flush=True);p+=1;time.sleep(1)
    return out
def ou_auto():
    f=H+'/ou_auto.pdf'
    if not os.path.exists(f): open(f,'wb').write(get('https://www.osmania.ac.in/AutonomusCollege-.pdf',True))
    t=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout
    out=[]
    for blk in re.split(r'\n(?=\s{1,6}\d{4}\s{2,})',t)[1:]:
        lines=blk.split('\n');first=re.sub(r'^\s*\d{4}\s+','',lines[0])
        name=(re.split(r'\s{3,}|,',first.strip())[0] or re.split(r'\s{3,}|,',lines[1].strip())[0]).strip()
        ems=[e for e in EM.findall(blk) if e!='info@sfc.ac.in' or 'Francis' in name]
        if name and ems: out.append(dict(name=name,place='Hyderabad',email=ems[0].lower().rstrip('.'),phone='',src='https://www.osmania.ac.in/AutonomusCollege-.pdf',body='Osmania University'))
    return out
if __name__=='__main__':
    R=ncte()+ou_auto()
    with open(OUT,'w') as f:
        for r in R: f.write(json.dumps(r)+'\n')
    print(len(R))

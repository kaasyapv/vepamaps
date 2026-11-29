# Give every institution the best contact email we can source, labelled by how direct it is.
# Tiers: official website (vemail) > same campus > manabadi.co.in listing > group head office > district office (schools).
# Writes data_enriched.json (build.py picks up email/email_src/email_kind) and verified_directory.csv.
import json,re,csv,difflib,collections,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import enrich as e
H=os.path.dirname(os.path.abspath(__file__))
D=json.load(open(H+'/data_all.json'))
DEO={'Mahabubnagar':'deo_mbnr@yahoo.co.in','Wanaparthy':'deowanaparthy@gmail.com','Nagarkurnool':'deongkl40@gmail.com','Jogulamba Gadwal':'deogadwal@gmail.com','Narayanpet':'deonrpt@gmail.com','Rangareddy':'deo.rrd@gmail.com','Medchal-Malkajgiri':'deo.medchal@gmail.com','Vikarabad':'deo.vikarabad@gmail.com','Hyderabad':'deo_hydbad@yahoo.co.in','Medak':'deomedak2016@gmail.com','Sangareddy':'deosangareddy@gmail.com','Siddipet':'deosiddipet@gmail.com','Nizamabad':'deo_nzb@yahoo.co.in','Kamareddy':'deokamareddy@gmail.com','Adilabad':'deo_adb@yahoo.co.in','Nirmal':'deonirmal2016@gmail.com','Kumuram Bheem Asifabad':'deokumrambheem@gmail.com','Mancherial':'deomncl@gmail.com','Karimnagar':'deo.karimnagar@yahoo.com','Rajanna Sircilla':'deosiricilla@gmail.com','Jagtial':'deojagtial123@gmail.com','Peddapalli':'deopeddapalli@gmail.com','Warangal':'deowglrural@gmail.com','Jangaon':'deojangaon@gmail.com','Jayashankar Bhupalpally':'deojayshankar@gmail.com','Mulugu':'deomulugu@gmail.com','Mahabubabad':'deomahbad@gmail.com','Khammam':'deo_khm@yahoo.co.in','Bhadradri Kothagudem':'deobhadradri@gmail.com','Nalgonda':'deo_nlg@yahoo.co.in','Suryapet':'deo_spt@yahoo.com','Yadadri Bhuvanagiri':'deo_ydd@yahoo.com'}
DEO_SRC='https://schooledu.telangana.gov.in/ISMS/contactus.do'
# group head offices, each address read off the group's own site on 2026-11-29
GROUP=[(r'narayana','info@narayanagroup.com','https://www.narayanagroup.com/contact-us'),
       (r'bhashyam|bhasyam','info@bhashyamschools.com','https://bhashyamschools.com/'),
       (r'kendriya|\bkv\b','ro-hyderabad@kvs.gov.in','https://rohyderabad.kvs.gov.in/en/contact-us/')]
# major institutions: address read on the institution's own site or official PDF, 2026-11-29
MAJORS=[(r'national institute of technology,? warangal|nit warangal|\bnitw\b','registrar@nitw.ac.in','https://nitw.ac.in/api/static/files/newcommunicationbook_2024-8-3-9-33-15.pdf'),
 (r'indian institute of technology,? hyderabad|iit hyderabad|\biith\b','registrar@iith.ac.in','https://iith.ac.in/registrar/registrar_profile/'),
 (r'osmania university','registrar@osmania.ac.in','https://osmania.ac.in/registrar.php'),
 (r'university of hyderabad|hyderabad central university','registrar@uohyd.ac.in','https://uohyd.ac.in/'),
 (r'international institute of information technology|iiit hyderabad|\biiit\b','query@iiit.ac.in','https://www.iiit.ac.in/contact/'),
 (r'jayashankar.*agricultur|pjts|agricultur\w* research inst','registrar@pjtau.edu.in','https://www.pjtau.edu.in/'),
 (r'telugu university|potti sreeramulu','registrar@teluguuniversity.ac.in','https://teluguuniversity.ac.in/'),
 (r'sha?tha?vahana university|satavahana','registrarsatavahana@gmail.com','https://satavahana.ac.in/'),
 (r'\bnird|rural development and panchayati','dg@nird.gov.in','http://nirdpr.org.in/'),
 (r'\bngri\b|national geo\w+ research','director.ngri@csir.res.in','https://www.ngri.res.in/'),
 (r'\bcrida\b|dryland agriculture','director.crida@icar.org.in','http://www.icar-crida.res.in/'),
 (r'l\.? ?v\.? prasad|lvpei','appointment@lvpei.org','https://lvpei.org/contact-us/contact-hyderabad'),
 (r'\bmlrit\b|mlr institute','coe@mlrinstitutions.ac.in','https://mlrit.ac.in/'),
 (r'\bvnr\b|vignana jyothi','info@vnrvjiet.ac.in','https://vnrvjiet.ac.in/'),
 (r'\bgriet\b|gokaraju','info@griet.ac.in','https://www.griet.ac.in/2023/AICTE%20Mandatory%20Disclosure%202022-23.pdf'),
 (r'chaitanya deemed|chaitanya \(deemed','registrar@cdu.ac.in','https://chaitanya.edu.in/'),
 (r'rajiv gandhi institute of medical|\brims\b','rimsadilabad@yahoo.com','https://rimsadilabad.org/'),
 (r'indian institute of chemical technology|\biict\b','director.iict@csir.res.in','https://www.iict.res.in/'),
 (r'national institute of nutrition','director.nin@icmr.gov.in','https://www.nin.res.in/'),
 (r'\bbits\b|birla institute','gad@hyderabad.bits-pilani.ac.in','https://www.bits-pilani.ac.in/hyderabad/'),
 (r'\beflu\b|english and foreign languages','registrar@efluniversity.ac.in','https://www.efluniversity.ac.in/'),
 (r'nalsar','registrar@nalsar.ac.in','https://www.nalsar.ac.in/'),
 (r'\bmanage\b|agricultural extension management','helpline@manage.gov.in','https://www.manage.gov.in/'),
 (r'niper','info.niperhyd@niperhyd.ac.in','https://niperhyd.ac.in/'),
 (r'mahindra university|ecole centrale','info@mahindrauniversity.edu.in','https://www.mahindrauniversity.edu.in/'),
 (r'woxsen','admissions@woxsen.edu.in','https://woxsen.edu.in/'),
 (r'kaloji|knruhs','helpdesk.knruhs@gmail.com','https://knruhs.telangana.gov.in/'),
 (r'^telangana university','registrar@telanganauniversity.ac.in','https://www.telanganauniversity.ac.in/'),
 (r'mahatma gandhi university','registrarmgu2007@gmail.com','https://mguniversity.ac.in/'),
 (r'ambedkar open university|braou','helpdesk@braou.ac.in','https://www.braou.ac.in/'),
 (r'rgukt|rajiv gandhi university of knowledge','enquiries@rgukt.ac.in','https://www.rgukt.ac.in/'),
 (r'jnafau|fine arts.*university','registrar@jnafau.ac.in','https://jnafau.ac.in/'),
 (r'veterinary university|pvnr','registrar@pvnrtvu.ac.in','https://pvnrtvu.ac.in/'),
 (r'gandhi medical college','gmc_hyd@nic.in','https://gmcsecunderabad.org/'),
 (r'\bccmb\b|cellular (and|&) molecular','director@ccmb.res.in','https://oldwebsite.ccmb.res.in/About-CCMB/Contact'),
 (r'\bgitam\b','gat@gitam.edu','https://www.gitam.edu/assets/online-exam/Frequently-asked-questions-on-technical-issues.pdf')]
BUILDING=re.compile(r'department|departmant|\bdept|\blab\b|laborator|hostel|\bblock\b|building|\bhall\b|complex|centre|center|office|library|auditorium|ground|workshop|canteen|dining|\bgate\b|lobby|\broom\b|\bfees\b|division|\bunit\b|campus|quarters|academic|\bnab\b|incubat|seminar')
SCH=re.compile(r'school|zphs|z\.?p\.?h\.?s|\bzp\b|zilla|vidyalay|upps|mpps|mpups|gurukul|kgbv|kasturba|anganwadi|ashram|primary|high')
def school(d): return d['type'] in ('school','kindergarten') or bool(SCH.search(d['name'].lower()))
METRO={'Hyderabad','Rangareddy','Medchal-Malkajgiri','Sangareddy'}
def same_area(a,b): return a==b or (a in METRO and b in METRO)
def norm(n):
    n=n.lower().replace('&',' and ')
    for a,b in ((r'\bjr\b\.?|\bjnr\b','junior'),(r'\bgovt\b\.?','government'),(r'\bz\.?p\.?h\.?s\b','zilla parishad high school'),(r'\bhs\b','high school'),(r'\bengg\b\.?','engineering'),(r'\bcollage\b','college')):
        n=re.sub(a,b,n)
    n=' '.join(re.findall(r'[a-z0-9]+',n))
    return re.sub(r'\b([a-z]) (?=[a-z]\b)',r'\1',n)  # 'p g' -> 'pg', 'b v raju' -> 'bv raju'
GEN=(e.GEN-{'women','girls','boys'})|set('zilla parishad mandal upper government telangana hyderabad high junior senior'.split())
KINDS=[('university',r'universit'),('pharmacy',r'pharm'),('bed',r'college of education|\bb\.? ?ed\b|teacher'),('law',r'\blaw\b'),('medical',r'medical|nursing|dental|ayurved|homoeo|hospital|unani|paramedical'),
 ('poly',r'polytechnic'),('mgmt',r'management|business|\bmba\b|\bmca\b'),('engineering',r'engineering|technolog|\bengg'),('junior',r'junior|\bjr\b|jnr|intermediate|kalashala|kalasala'),
 ('degree',r'degree|\bp\.?g\b|post ?graduate|arts|commerce|science'),('school',r'school|high|primary|vidyalay|zphs|upps|mpps|montessori|kindergarten|convent|grammar|gurukul')]
def kind(n):
    n=norm(n);return next((k for k,p in KINDS if re.search(p,n)),None)
def key(n): return {w for w in re.findall(r'[a-z]{3,}',norm(n)) if w not in GEN}
def dist_of(mdist):
    m=re.sub(r'[^a-z]','',mdist.lower())[:5]
    alias={'hanum':'Warangal','komar':'Kumuram Bheem Asifabad','kumur':'Kumuram Bheem Asifabad','jagit':'Jagtial','yadad':'Yadadri Bhuvanagiri','medch':'Medchal-Malkajgiri','rajan':'Rajanna Sircilla','siric':'Rajanna Sircilla','bhoop':'Jayashankar Bhupalpally','jayas':'Jayashankar Bhupalpally'}
    if m in alias: return alias[m]
    return next((k for k in DEO if re.sub(r'[^a-z]','',k.lower())[:5]==m),None)
def clean(x):
    for c in re.split(r'[\s,;/]+',x.strip()):
        c=c.strip('.').lower()
        if e.EM.fullmatch(c) and not re.search(r'example|test@|xyz@|abc@|^(careers?|jobs?|hr|recruit\w*|webmaster|noreply|no-reply)@',c): return c
    return ''
# manabadi index (Telangana, valid email)
M=[]
P=H+'/web_lookup/manabadi.jsonl'
for l in open(P) if os.path.exists(P) else []:
    r=json.loads(l);parts=[p.strip() for p in r['name'].split(',')]
    if parts[-1]!='Telangana': continue
    em=clean(r['email'])
    if em: M.append(dict(n=norm(parts[0]),k=key(parts[0]),d=dist_of(parts[-2]) if len(parts)>2 else None,email=em,src=f"https://www.manabadi.co.in/{r['id'][0]}/{r['id'][1:]}/x",raw=parts[0],kd=kind(parts[0]),addr=r['address'].lower()))
byk=collections.defaultdict(list)
for m in M:
    for w in m['k']: byk[w].append(m)
import math
CEN={k:(sum(x['lat'] for x in v)/len(v),sum(x['lon'] for x in v)/len(v)) for k,v in __import__('itertools').groupby(sorted(D,key=lambda x:x['district']),key=lambda x:x['district']) for v in [list(v)]}
def near2(d): return set(sorted(CEN,key=lambda k:(CEN[k][0]-d['lat'])**2+((CEN[k][1]-d['lon'])*math.cos(math.radians(d['lat'])))**2)[:2])
def manabadi(d,byk=byk):
    k=key(d['name']);n=norm(d['name'])
    if not k-{'girls','boys','women'}: return None
    pool={id(m):m for w in k for m in byk.get(w,[])}.values()
    kd=kind(d['name'])
    if len({m['email'] for m in pool if m['k']==k and m['kd']==kd})>2: return None  # chain or common name: >2 listings statewide, branch can't be told apart
    c=[m for m in pool if m['kd']==kd and m['k']==k and difflib.SequenceMatcher(None,m['n'],n).ratio()>=0.75 and m['d'] and (same_area(m['d'],d['district']) or m['d'] in near2(d))]
    if d['city']:
        cc=[m for m in c if d['city'].lower() in m['addr']]
        if cc: c=cc
    ems={m['email'] for m in c}
    return c[0] if len(ems)==1 or (len(c)==2 and c[0]['n']==c[1]['n']==n) else None  # ponytail: >1 branch email in the area and no locality to pick one, skip rather than guess
JUNK=re.compile(r'^you@|^name@|^your|@email\.com$|example\.|@domain\.|@sample')
def main():
    MXok=lambda x:e.mx(x.split('@')[1])
    own=collections.defaultdict(list)
    for d in D:
        if d.get('vemail') and not JUNK.search(d['vemail']): own[frozenset(key(d['name']))].append(d)
    n=collections.Counter()
    MP=H+'/web_lookup/manual_matches.json'
    SF=H+'/web_lookup/search_found.jsonl'
    FOUND={i:json.loads(l) for l in (open(SF) if os.path.exists(SF) else []) for i in json.loads(l)['ids']}
    GF=H+'/web_lookup/gov_found.jsonl'
    GOV={json.loads(l)['idx']:json.loads(l) for l in (open(GF) if os.path.exists(GF) else [])}
    SHORTFREE=re.compile(r'^[a-z]{1,7}@(gmail|yahoo|hotmail)\.')  # e.g. genesis@gmail.com: almost never the school's own inbox
    MANUAL={i:m for m in (json.load(open(MP)) if os.path.exists(MP) else []) for i in m['ids']}
    for i,d in enumerate(D):
        for f in('email_c','email_src','email_kind'): d.pop(f,None)
        if d.get('vemail') and JUNK.search(d['vemail']): d.pop('vemail');d.pop('vsrc',None) if not d.get('vphone') else None
        if d.get('vemail'):
            d['email_c'],d['email_src'],d['email_kind']=d['vemail'],d.get('vsrc',''),'Institution (official website)';n['own']+=1;continue
        mj=next((g for g in MAJORS if re.search(g[0],d['name'].lower())),None)
        if mj and kind(d['name'])!='school':
            d['email_c'],d['email_src'],d['email_kind']=mj[1],mj[2],'Institution (official website)';n['major']+=1;continue
        k=frozenset(key(d['name']))
        sib=[s for s in own.get(k,[]) if k and same_area(s['district'],d['district']) and kind(s['name'])==kind(d['name']) and difflib.SequenceMatcher(None,norm(s['name']),norm(d['name'])).ratio()>=0.75]
        if sib:
            d['email_c'],d['email_src'],d['email_kind']=sib[0]['vemail'],'same institution as "'+sib[0]['name']+'" ('+sib[0].get('vsrc','')+')','Institution (official website)';n['campus']+=1;continue
        g=GOV.get(i)
        if g and not SHORTFREE.match(g['email']) and MXok(g['email']):
            d['email_c'],d['email_src'],d['email_kind']=g['email'],g['src'],g['kind'];n['gov']+=1;continue
        m=manabadi(d)
        if m and MXok(m['email']):
            d['email_c'],d['email_src'],d['email_kind']=m['email'],m['src']+' (listed as "'+m['raw']+'")','Institution (directory listing)';n['manabadi']+=1;continue
        mm=MANUAL.get(i)
        if mm and MXok(mm['email']):
            d['email_c'],d['email_src'],d['email_kind']=mm['email'],mm['src']+' (listed as "'+mm['raw']+'", match checked by hand)','Institution (directory listing)';n['manabadi_manual']+=1;continue
        sf=FOUND.get(i)
        if sf and MXok(sf['email']):
            own_site=sf['email'].split('@')[1] in sf['src']
            d['email_c'],d['email_src'],d['email_kind']=sf['email'],sf['src'],'Institution (official website)' if own_site else 'Institution (web listing)';n['websearch']+=1;continue
        g=next((g for g in GROUP if re.search(g[0],d['name'].lower())),None)
        if g:
            d['email_c'],d['email_src'],d['email_kind']=g[1],g[2],'Group head office';n['group']+=1;continue
        if school(d):
            d['email_c'],d['email_src'],d['email_kind']=DEO[d['district']],DEO_SRC+' (District Educational Officer, '+d['district']+')','District Education Office (not the school)';n['deo']+=1;continue
        n['none']+=1
    # second pass: campus buildings (departments, labs, hostels) take the nearest institution's email within 800 m
    import math
    srcs=[x for x in D if x.get('email_kind')=='Institution (official website)' and x['type'] in ('university','college','research_institute') and not BUILDING.search(x['name'].lower())]
    for d in D:
        if d.get('email_c') or not BUILDING.search(d['name'].lower()) or re.search(r'coaching|training|academy|ground|\bit\b|icai|veterinary|school',d['name'].lower()): continue
        best=min(srcs,key=lambda x:(x['lat']-d['lat'])**2+((x['lon']-d['lon'])*math.cos(math.radians(d['lat'])))**2)
        m=111000*math.hypot(best['lat']-d['lat'],(best['lon']-d['lon'])*math.cos(math.radians(d['lat'])))
        if re.search(r'institut|college|centre|center|hospital|universit|foundation',d['name'].lower()) and not key(d['name'])&key(best['name']): continue
        if m<=800:  # ponytail: nearest-neighbour, can pick a neighbouring college in dense areas; 800 m keeps that rare
            d['email_c'],d['email_src'],d['email_kind']=best['email_c'],f'nearest institution "{best["name"]}", {int(m)} m away ({best["email_src"]})','Parent campus (nearest institution)';n['campus_bldg']+=1;n['none']-=1
    # third pass: junior colleges with nothing better reach the Telangana Board of Intermediate Education helpdesk
    for d in D:
        if not d.get('email_c') and re.search(r'junior|\bjr\b|intermediate',norm(d['name'])):
            d['email_c'],d['email_src'],d['email_kind']='helpdesk-ie@telangana.gov.in','https://acadtsbie.cgg.gov.in (TGBIE helpdesk)','Intermediate Board (not the college)';n['tgbie']+=1;n['none']-=1
    # fourth pass: everything still empty gets the closest body that can forward it, labelled as such
    NAMED=[(r'tifr','director@tifrh.res.in','https://www.tifrh.res.in (office order)','Institution (official website)'),
      (r'national remote sensing|\bnrsc\b','feedback@nrsc.gov.in','https://www.nrsc.gov.in/nrscnew/OT_contact.php','Institution (official website)'),
      (r'jamia nizamia','fatwajamianizamia@yahoo.com','https://jamianizamia.org/hostel-en.php','Institution (official website)'),
      (r'naresh ?it\b|naresh i tech','info@nareshit.com','https://www.manabadi.co.in/T/83/AddReview.aspx','Institution (directory listing)'),
      (r'holy mary','principalhitscoe@gmail.com','https://www.manabadi.co.in/C/1673/Holy-Mary-Inst.-of-Technology-','Group head office'),
      (r'^ku college|kakatiya','registrar@kakatiya.ac.in','https://kakatiya.ac.in/web/notifications/1729_Scan 18 Sep 2019(1).pdf','Affiliating university (not the college)'),
      (r'jntu|j i hub|directorate of university exam|examination branch|exam branch|alumni affairs','pa2registrar@jntuh.ac.in','https://jntuh.ac.in/registrar','Parent campus (nearest institution)')]
    UNIV={'registrar@osmania.ac.in':('https://osmania.ac.in/registrar.php','Hyderabad Rangareddy Medchal-Malkajgiri Vikarabad Sangareddy Medak Siddipet'),
      'registrar@kakatiya.ac.in':('https://kakatiya.ac.in/web/notifications/1729_Scan 18 Sep 2019(1).pdf','Warangal Hanumakonda Jangaon Jayashankar_Bhupalpally Mulugu Mahabubabad Khammam Bhadradri_Kothagudem Adilabad Nirmal Mancherial Kumuram_Bheem_Asifabad'),
      'registrarsatavahana@gmail.com':('https://satavahana.ac.in/','Karimnagar Peddapalli Jagtial Rajanna_Sircilla'),
      'registrarmgu2007@gmail.com':('https://mguniversity.ac.in/','Nalgonda Suryapet Yadadri_Bhuvanagiri'),
      'registrar@telanganauniversity.ac.in':('https://www.telanganauniversity.ac.in/','Nizamabad Kamareddy'),
      'registrar@palamuruuniversity.ac.in':('https://www.notopedia.com/college-details/11347/Palamuru-University,-Mahbubnagar-A-State-University-','Mahabubnagar Wanaparthy Nagarkurnool Jogulamba_Gadwal Narayanpet')}
    UOF={dd.replace('_',' '):(e,s) for e,(s,ds) in UNIV.items() for dd in ds.split()}
    KIDS=re.compile(r'kid|montessori|shis[hu]u|vidyalay|vidya ?(mandir|niketan|nikethan)|vidyalam|\bawc\b|play ?school|little|florets|telugu medium|madr[a]?sa|hostel|welfare|tswreis|student home')
    own=[x for x in D if (x.get('email_kind') or '').startswith('Institution')]
    for d in D:
        if d.get('email_c'): continue
        nm=norm(d['name']);k=kind(d['name'])
        hit=next((h for h in NAMED if re.search(h[0],nm)),None)
        if hit: d['email_c'],d['email_src'],d['email_kind']=hit[1],hit[2],hit[3]
        elif BUILDING.search(d['name'].lower()) or re.search(r'\bblock\b|department|library|centre|center|bhavan|lobby|ground',nm):
            b=min(own,key=lambda x:(x['lat']-d['lat'])**2+((x['lon']-d['lon'])*math.cos(math.radians(d['lat'])))**2)
            m=111000*math.hypot(b['lat']-d['lat'],(b['lon']-d['lon'])*math.cos(math.radians(d['lat'])))
            if m<=400: d['email_c'],d['email_src'],d['email_kind']=b['email_c'],f'nearest institution "{b["name"]}", {int(m)} m away ({b["email_src"]})','Parent campus (nearest institution)'
        if d.get('email_c'): pass
        elif KIDS.search(nm) and d['district'] in DEO: d['email_c'],d['email_src'],d['email_kind']=DEO[d['district']],DEO_SRC+' (District Educational Officer, '+d['district']+')','District Education Office (not the school)'
        elif k in ('engineering','pharmacy','mgmt'): d['email_c'],d['email_src'],d['email_kind']='pa2registrar@jntuh.ac.in','https://jntuh.ac.in/registrar','Affiliating university (not the college)'
        elif k=='medical': d['email_c'],d['email_src'],d['email_kind']='helpdesk.knruhs@gmail.com','https://knruhs.telangana.gov.in/','Affiliating university (not the college)'
        elif k=='poly' or 'polytechnic' in nm: d['email_c'],d['email_src'],d['email_kind']='admin.sbtet@gmail.com','https://www.indiastudychannel.com/universities/1388-state-board-of-technical-education-and-training','Technical Education Board (not the college)'
        elif (d['type'] in ('college','university') or k) and d['district'] in UOF: d['email_c'],(s,_)=UOF[d['district']],UNIV[UOF[d['district']][0]];d['email_c']=d['email_c'][0];d['email_src'],d['email_kind']=s,'Affiliating university (not the college)'
        elif d['district'] in DEO: d['email_c'],d['email_src'],d['email_kind']=DEO[d['district']],DEO_SRC+' (District Educational Officer, '+d['district']+')','District Education Office (no institution email found)'
        if d.get('email_c'): n['fallback']+=1;n['none']-=1
    json.dump(D,open(H+'/data_enriched.json','w'),separators=(',',':'))
    from study import is_study
    S=[d for d in D if is_study(d)]
    with open(H+'/verified_directory.csv','w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['Institution','Type','District','Email','Email type','Email source','Verified phone','Website','Google Maps'])
        for d in sorted(S,key=lambda d:(d.get('email_kind','~'),d['district'],d['name'])):
            w.writerow([d['name'],d['type'],d['district'],d.get('email_c',''),d.get('email_kind',''),d.get('email_src',''),d.get('vphone',''),d['website'],d['gmaps']])
    q=lambda x:str(x).replace('"','""')
    with open(H+'/sheet_import.csv','w',newline='',encoding='utf-8') as f:  # same row order and columns A-L as the Google Sheet, plus M
        w=csv.writer(f);w.writerow(['Institution','Type','District (nearest HQ, approx.)','Email','Verified phone','Email source','Website','Photo','Google Maps (reviews & photos)','Directions','Latitude','Longitude','Email type'])
        for d in S:
            w.writerow([d['name'],d['type'],d['district'],d.get('email_c',''),d.get('vphone',''),d.get('email_src',''),d['website'],
              f'=IMAGE("{q(d["image"])}")' if d.get('image') else '',f'=HYPERLINK("{q(d["gmaps"])}","Open in Google Maps")',
              f'=HYPERLINK("https://www.google.com/maps/dir/?api=1&destination={d["lat"]},{d["lon"]}","Directions")',d['lat'],d['lon'],d.get('email_kind','')])
    print(dict(n),'manabadi index',len(M))
if __name__=='__main__': main()

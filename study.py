# Keep only study-related institutions: schools, kindergartens, colleges, universities, research institutes,
# academic coaching (IIT/NEET/GATE/GRE/GMAT/CAT/IAS/IELTS), tuition and language schools.
# Drops driving schools, hobby/arts classes (music, dance, martial arts, art, film, culinary), sports grounds,
# hostels, hospitals, government staff academies and non-institution map points (bus stop, lobby, auditorium).
import re
DROP_TYPES={'driving_school','music_school','conference_centre'}
DROP=re.compile(r'driving|testing track|martial|karate|taekwondo|kung ?fu|judo|boxing|yoga|\bgym\b|fitness|swimming|skating|'
    r'\bdance\b|\bmusic\b|natya|sangeet|\btailor|beauty|parlou?r|salon|culinary|cooking|\bfilm\b|pixxel arts|drawing lab|'
    r'\bcricket\b|basket ?ball|football|badminton|\bsports?\b|ground(s)?\b|play ?ground|(?<!& boys )hostel|quarters|bus stop|lobby|auditorium|'
    r'convention|exhibition|cyber ?cafe|desktop|police academy|excise academy|warfare|railway institute|drone|'
    r'human resources development institute|^hcl$|^arts$|^sk$|^kpr$|^crc$|xyz educational|^educational institution$|(?<!kinder)(?<!kinder )garden|rice mill')
HOSP_OK=re.compile(r'medical college|institute of medical|medical sciences|college')
def is_study(d):
    n=d['name'].lower().strip()
    if d['type'] in DROP_TYPES or DROP.search(n): return False
    if d['type']=='hospital' or 'hospital' in n: return bool(HOSP_OK.search(n))
    return True
if __name__=='__main__':
    import json,collections
    D=json.load(open('data_all.json'))
    out=[d for d in D if not is_study(d)]
    print(len(D),'->',len(D)-len(out),'dropped',len(out))
    for d in out: print(' ',d['type'],'|',d['name'])
    assert not is_study(dict(name='Zen Driving School',type='school')) and is_study(dict(name='Kamineni Institute Of Medical Sciences Hospital',type='hospital'))
    assert is_study(dict(name='SR&BGNR Arts and Science College',type='college')) and is_study(dict(name='Vision ias coaching center',type='x'))

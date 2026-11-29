# usage: python3 add_found.py '<json list of [todo3_index, email, source_url]>'  -> appends to search_found.jsonl
import json,sys,os
H=os.path.dirname(os.path.abspath(__file__));R=json.load(open(H+'/'+os.environ.get('TODO','todo_search3.json')))
with open(H+'/search_found.jsonl','a') as f:
    for i,em,src in json.loads(sys.argv[1]): f.write(json.dumps(dict(ids=R[i][0] if isinstance(R[i][0],list) else [R[i][0]],name=R[i][1],email=em.lower(),src=src))+'\n')
print(sum(1 for _ in open(H+'/search_found.jsonl')))

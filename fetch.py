import os; os.makedirs("schema",exist_ok=True)
import json,glob,urllib.request,urllib.parse,concurrent.futures,re,pathlib,hashlib
def get(u):
 try:
  p=pathlib.Path('schema/'+hashlib.md5(u.encode()).hexdigest()+'.json')
  if not p.exists(): p.write_bytes(urllib.request.urlopen(u,timeout=25).read())
  d=json.loads(p.read_bytes());print(u.split('/')[-3],len(p.read_bytes()),flush=True)
  return {urllib.parse.urljoin(u,s.split('#')[0]) for s in re.findall(r'"\$ref":\s*"([^"]+)"',json.dumps(d)) if not s.startswith('#')}
 except Exception as e:print(u,e);return set()
todo={json.load(open(f))['$schema'] for f in glob.glob('powerbi/**/*.json',recursive=True)}
seen=set()
while todo:
 seen|=todo;todo=set.union(*concurrent.futures.ThreadPoolExecutor(8).map(get,todo))-seen
json.dump(sorted(seen),open('schema/list.json','w'))

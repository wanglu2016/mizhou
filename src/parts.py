"""Split into a NEW directory or check published bytes against a trusted local manifest."""
from pathlib import Path
from hashlib import sha256
import argparse,json,urllib.request,urllib.parse
p=argparse.ArgumentParser()
p.add_argument('mode',choices=['split','check'])
p.add_argument('source',help='input file or trusted local manifest.json')
p.add_argument('destination',help='new directory or public directory URL or local directory')
p.add_argument('--size',type=int,default=3900000)
a=p.parse_args()
src=Path(a.source)
if a.mode=='split':
 if not 0<a.size<=128*1024**2 or not src.is_file() or not src.stat().st_size:p.error('invalid chunk size or source')
 folder=Path(a.destination);folder.mkdir(parents=True,exist_ok=False)
 h=sha256();parts=[]
 with src.open('rb') as f:
  while data:=f.read(a.size):
   name=f'part-{len(parts):05d}.bin'
   (folder/name).write_bytes(data);h.update(data)
   parts.append(dict(name=name,size=len(data),sha256=sha256(data).hexdigest()))
 m=dict(file=src.name,size=src.stat().st_size,sha256=h.hexdigest(),parts=parts)
 (folder/'manifest.json').write_text(json.dumps(m,indent=2),encoding='utf8')
else:
 m=json.loads(src.read_text(encoding='utf8'))
 base=a.destination.rstrip('/')+'/'
 def read(name,size):
  if base.startswith(('https://','http://')):
   with urllib.request.urlopen(base+urllib.parse.quote(name),timeout=60) as r:return r.read(size+1)
  return (Path(base)/name).read_bytes()
 if read('manifest.json',src.stat().st_size)!=src.read_bytes():raise SystemExit('manifest mismatch')
 h=sha256();total=0
 for i,d in enumerate(m['parts']):
  name=f'part-{i:05d}.bin'
  if d['name']!=name:raise SystemExit('unexpected order')
  data=read(name,d['size'])
  if len(data)!=d['size'] or sha256(data).hexdigest()!=d['sha256']:raise SystemExit('mismatch: '+name)
  h.update(data);total+=len(data)
 if h.hexdigest()!=m['sha256'] or total!=m['size']:raise SystemExit('aggregate mismatch')
print(m['file'],len(m['parts']),m['size'],m['sha256'])

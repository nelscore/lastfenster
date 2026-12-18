"""HTTP acceptance test for Docker and the exact embedded executable."""
import urllib.request as req,urllib.error,zipfile,io,time
from pathlib import Path
base='http://127.0.0.1:8080/'
http=req.build_opener(req.ProxyHandler({}))
def read(name):
    with http.open(base+name,timeout=5) as r:
        return r.read()
for attempt in range(25):
    try:
        assert read('healthz')==b'ok\n'
        break
    except OSError:
        if attempt==24: raise
        time.sleep(.2)
for p in Path('deploy/public').iterdir():
    if p.is_file():
        assert read(p.name)==p.read_bytes(),p
assert b'LASTFENSTER' in read('')
for name,entry in [('PowerBI.zip','powerbi/Lastfenster.pbip'),('Lastfenster-v4.zip','Dockerfile')]:
    with zipfile.ZipFile(io.BytesIO(read(name))) as z:
        assert entry in z.namelist() and z.testzip() is None
try: read('.env')
except urllib.error.HTTPError as e: assert e.code==404
else: raise ValueError('unexpected private path')
print('PASS /healthz, homepage, all public bytes, ZIP integrity and private path 404')

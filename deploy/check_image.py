"""Verify the saved image and smoke-test the exact entrypoint on Linux amd64."""
import io,tarfile,json,os,hashlib,subprocess,sys,tempfile,gzip
from pathlib import Path
with tarfile.open('Lastfenster-linux-amd64.tar.gz') as img:
    item=json.load(img.extractfile('manifest.json'))[0]
    assert any(t.endswith('lastfenster:4.1') for t in item['RepoTags'])
    cfg=json.load(img.extractfile(item['Config']))
    assert cfg['architecture']=='amd64' and cfg['os']=='linux'
    assert cfg['config']['User']=='65532:65532' and cfg['config']['Entrypoint']==['/lastfenster']
    part=img.extractfile(item['Layers'][0]).read()
    if part[:2]==b'\x1f\x8b': part=gzip.decompress(part)
    assert cfg['rootfs']['diff_ids']==['sha256:'+hashlib.sha256(part).hexdigest()]
    with tarfile.open(fileobj=io.BytesIO(part)) as layer:
        assert layer.getnames()==['lastfenster']
        data=layer.extractfile('lastfenster').read()
with tempfile.TemporaryDirectory() as path:
    exe=Path(path)/'lastfenster'
    exe.write_bytes(data)
    exe.chmod(0o755)
    proc=subprocess.Popen([str(exe)],env={**os.environ,'LISTEN_ADDR':'127.0.0.1:8080'})
    try:
        subprocess.run([sys.executable,'deploy/smoke.py'],check=True)
        assert proc.poll() is None
    finally:
        proc.terminate()
        proc.wait()

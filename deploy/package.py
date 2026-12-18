"""Assemble static release with download links that also work in the container."""
import shutil,zipfile,subprocess,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def archive(target,paths):
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(paths):
            if p.is_file():
                entry=zipfile.ZipInfo(p.as_posix(),(2026,12,18,0,0,0))
                entry.external_attr=(0o100755 if p.name=='run.sh' else 0o100644)<<16
                z.writestr(entry,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(target) as z: assert z.testzip() is None
archive('PowerBI.zip',[*Path('powerbi').rglob('*'),Path('DESKTOP.md'),Path('acceptance.dax'),Path('DesktopChecks.dax'),Path('Verify-Desktop.ps1'),Path('START-HERE.md')])
out=Path('deploy/public')
if out.exists():shutil.rmtree(out)
shutil.copytree('dashboard',out,ignore=shutil.ignore_patterns('*.ndjson','.DS_Store'))
shutil.copy('PowerBI.zip',out)
if not Path('release-files.txt').exists():
    paths=[Path(x) for x in subprocess.check_output(['git','ls-files','-z']).decode().split('\0') if x]
else:
    paths=[Path(x) for x in Path('release-files.txt').read_text().splitlines()]
assert all(p.is_file() for p in paths)
archive(out/'Lastfenster-v4.zip',paths)
print('Release files',len(paths))

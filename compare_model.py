"""Compare regenerated TOM definitions and M snapshots with the published model."""
import base64
import io
import json
import sys
import zipfile
from pathlib import Path
import pandas as pd

path = 'powerbi/Lastfenster.SemanticModel/model.bim'
with zipfile.ZipFile(sys.argv[1] if len(sys.argv)>1 else 'PowerBI.zip') as package:
    original = json.loads(package.read(path))
current = json.loads(Path(path).read_bytes())

def snapshots(model):
    tables = {}
    for table in model['model']['tables']:
        source = table['partitions'][0]['source']
        prefix, payload, suffix = source['expression'].split('"', 2)
        tables[table['name']] = pd.read_csv(io.BytesIO(base64.b64decode(payload, validate=True)))
        source['expression'] = prefix + '"<snapshot>"' + suffix
    return tables

published, rebuilt = snapshots(original), snapshots(current)
assert original == current, 'Model metadata, measures or M transformations changed'
for name, frame in published.items():
    pd.testing.assert_frame_equal(frame, rebuilt[name], rtol=1e-10, atol=1e-9, obj=name)
print(f'PASS {len(published)} embedded tables and exact model definitions')

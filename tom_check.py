"""Verify model metadata with Microsoft's Tabular Object Model on .NET 8."""
from pathlib import Path
import sys, json
import pythonnet
pythonnet.load('coreclr')
import clr
folder=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(folder))
for stem in ('Core','Tabular.Json','Tabular'):
    clr.AddReference(str(folder/('Microsoft.AnalysisServices.'+stem+'.dll')))
from Microsoft.AnalysisServices.Tabular import JsonSerializer
raw=Path('powerbi/Lastfenster.SemanticModel/model.bim').read_text()
db=JsonSerializer.DeserializeDatabase(raw)
out=JsonSerializer.SerializeDatabase(db)
model=json.loads(out)['model']
assert len(model['tables'])==len(json.loads(raw)['model']['tables'])
assert len(model['relationships'])==3
for table in model['tables']:
    assert table['partitions'][0]['source']['type']=='m'
    for measure in table.get('measures',[]): assert measure['expression']
print('TOM round trip:',db.Name,len(model['tables']),'tables',sum(len(t.get('measures',[])) for t in model['tables']),'measures')

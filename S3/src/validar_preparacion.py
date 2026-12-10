"""Control de infraestructura, no calificación ni validación de modelos."""
from pathlib import Path
from collections import Counter
import argparse, csv, hashlib, json, subprocess
import nbformat
from nbclient import NotebookClient
ROOT = Path(__file__).resolve().parents[2]
S1 = ROOT / 'S1'
S2 = ROOT / 'S2'
S3 = ROOT / 'S3'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def read_json(p):
    return json.loads(p.read_text(encoding='utf-8'))

def validar(local_copy=False):
    cfg = read_json(S3 / 'plan/protocolo_modelamiento.json')
    matrix = read_json(S3 / 'plan/matriz_cumplimiento.json')
    totals = Counter()
    ids = set()
    for r in matrix['criterios']:
        assert r['id'] not in ids and r['aceptacion'] and r['fuente'] and r['evidencia_prevista']
        ids.add(r['id']); totals[r['evaluacion']] += r['puntos']
        assert r['estado'] == 'pendiente_desarrollo'
    assert totals == {'F2': 96, 'S3': 105} and len(ids) == 10
    assert cfg['split']['train'] == .7 and cfg['split']['test'] == .3
    assert set(cfg['excluir_predictores']) == {'Revenue','PageValues'}
    m = read_json(S1 / 'manifest_analitico_S1.json')
    for rel, expected in m['archivos'].items():
        assert sha(S1 / rel) == expected, rel
    if not local_copy:
        diff = subprocess.check_output(['git','diff','--name-only',cfg['baseline_commit'],'HEAD','--','S1','S2'], cwd=ROOT, text=True)
        assert not diff.strip(), diff
        hs = (S2 / 'ENTREGA_SHA256.txt').read_text(encoding='utf-8').splitlines()
        for line in hs:
            if line.strip():
                digest, rel = line.split('  ',1)
                assert sha(ROOT / rel) == digest, rel
        print('S1/S2 sin cambios respecto a commit base; huellas S2:',len([x for x in hs if x.strip()]))
    with (S1 / 'datos_preparados/online_shoppers_mcar.csv').open(encoding='utf-8',newline='') as f:
        data = list(csv.DictReader(f))
    assert len(data) == 12330 and len(data[0]) == 18
    assert sum(r['Revenue'].lower() == 'true' for r in data) == 1908
    cols = cfg['variables_mcar']
    assert all(sum(r[c] == '' for r in data) == 1480 for c in cols)
    assert sum(all(r[c] == '' for c in cols) for r in data) == 173
    assert sum(all(r[c] != '' for c in cols) for r in data) == 9543
    with (S2 / 'resultados/resultados_validados_S3.csv').open(encoding='utf-8',newline='') as f:
        assert Counter(r['tipo'] for r in csv.DictReader(f)) == {'parametro':4,'contraste':3,'correlacion':5}
    assert read_json(S2 / 'resultados/protocolo_S3.json')['PageValues']['modelo_principal'] == 'excluir'
    for path in [ROOT/'Formativa2/Formativa2_Modelamiento.ipynb', S3/'Sumativa3_Modelamiento_Maestro.ipynb']:
        nb = nbformat.read(path,4); nbformat.validate(nb)
        for cell in nb.cells:
            if cell.cell_type == 'code':
                compile(cell.source, str(path), 'exec')
        executed = NotebookClient(nb,timeout=120,kernel_name='python3',resources={'metadata':{'path':str(ROOT)}}).execute()
        assert all(o.output_type != 'error' for c in executed.cells if c.cell_type == 'code' for o in c.outputs)
        print('Esqueleto ejecutado en memoria:',path.name)
    print('Matriz 96/105, protocolo, fuentes y esqueletos: OK. No se entrenaron modelos.')
    if local_copy: print('Alcance local parcial: no verifica manifiesto completo S2 ni git diff.')

if __name__ == '__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--local-copy',action='store_true'); validar(parser.parse_args().local_copy)

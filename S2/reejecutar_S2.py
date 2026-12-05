"""Reproducir y comparar S2 sin alterar los entregables versionados."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil, subprocess, sys, json
import pandas as pd, nbformat
from nbclient import NotebookClient
R=Path(__file__).resolve().parents[1]
subprocess.run([sys.executable,str(R/'S2/validar_S2.py')],check=True)
with TemporaryDirectory() as tmp:
 root=Path(tmp); shutil.copytree(R/'S1',root/'S1'); (root/'S2').mkdir();
 for name in ['Sumativa2_Simulacion.ipynb','validar_S2.py']:
  shutil.copy2(R/'S2'/name,root/'S2'/name)
 n=nbformat.read(root/'S2/Sumativa2_Simulacion.ipynb',4)
 NotebookClient(n,timeout=600,kernel_name='python3',resources={'metadata':{'path':str(root)}}).execute()
 nbformat.write(n,root/'S2/Sumativa2_Simulacion.ipynb')
 subprocess.run([sys.executable,str(root/'S2/validar_S2.py')],check=True)
 for p in sorted((R/'S2/resultados').glob('*.csv')):
  q=root/'S2/resultados'/p.name
  assert q.exists(),p.name
  pd.testing.assert_frame_equal(pd.read_csv(p),pd.read_csv(q),check_exact=False,rtol=1e-8,atol=1e-10)
 assert json.loads((R/'S2/resultados/protocolo_S3.json').read_text())==json.loads((root/'S2/resultados/protocolo_S3.json').read_text())
print('Reejecución independiente y comparación de todos los CSV: OK.')

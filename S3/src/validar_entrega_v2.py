"""Validación independiente de los archivos V2 cargados por Cristian.
No sobrescribe originales, no acredita autoría ni calificación.
"""
from pathlib import Path
import hashlib, json, re, zipfile, tempfile, shutil
import xml.etree.ElementTree as ET
import nbformat
import numpy as np
import pandas as pd
from nbclient import NotebookClient
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[2]
S3=ROOT/'S3'
MAN=S3/'ENTREGA_V2_SHA256.txt'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return ' '.join(s.replace('\u00a0',' ').split())
def integrity(root):
    lines=MAN.read_text().splitlines()
    assert len(lines)==7
    for line in lines:
        digest,rel=line.split('  ',1);p=(root/rel).resolve()
        assert p.is_relative_to(root) and sha(p)==digest,rel
def document_checks():
    pdf=PdfReader(S3/'informe/Sumativa3_Informe_Grupo8_V2.pdf')
    assert len(pdf.pages)==10
    txt=norm(' '.join(p.extract_text() for p in pdf.pages))
    for key in ['0,7538','71,50','10.000','0,02375','0,03371','2.000','1.122']:
        assert key in txt,key
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    with zipfile.ZipFile(S3/'informe/Sumativa3_Informe_Grupo8_V2.docx') as z:
        assert z.testzip() is None
        t=norm(' '.join(x.text or '' for x in ET.fromstring(z.read('word/document.xml')).findall('.//w:t',ns)))
        for key in ['0,7538','71,50','10.000','0,02375','0,03371','1.122']:assert key in t,key
    g=json.loads((S3/'presentacion/Guion_V2.json').read_text())
    assert [x['slide'] for x in g]==list(range(1,11))
    assert sum(x['seconds'] for x in g)==600
    assert all(sum(x['seconds'] for x in g if x['speaker']==p)==300 for p in ['Claudio','Cristian'])
    assert all(x['text'].strip() for x in g)
    script=PdfReader(S3/'presentacion/Sumativa3_Guion_Grupo8_V2.pdf')
    assert len(script.pages)==5
    ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
    with zipfile.ZipFile(S3/'presentacion/Sumativa3_Presentacion_Grupo8_V2.pptx') as z:
        assert z.testzip() is None
        for prefix in ['ppt/slides/slide','ppt/notesSlides/notesSlide']:
            assert len([k for k in z.namelist() if re.fullmatch(prefix+r'\d+\.xml',k)])==10
        slide_text=norm(' '.join(x.text or '' for i in range(1,11) for x in ET.fromstring(z.read(f'ppt/slides/slide{i}.xml')).findall('.//a:t',ns)))
        for key in ['0,7538','71,50','10.000','0,02375','0,03371','1.122']:assert key in slide_text,key
        for i,item in enumerate(g,1):
            note=norm(' '.join(x.text or '' for x in ET.fromstring(z.read(f'ppt/notesSlides/notesSlide{i}.xml')).findall('.//a:t',ns)))
            assert norm(item['text']) in note, i
    return len(pdf.pages),len(g),sum(len(x['text'].split()) for x in g)
def numeric_checks():
    d=S3/'resultados/etapas10_12'
    t=pd.read_csv(d/'desempeno.csv')
    r=t.query("metodo=='BIC' and particion=='test' and criterio=='F1_OOF_train'").iloc[0]
    assert tuple(r[['TN','FP','FN','TP']].astype(int))==(2005,1122,163,409)
    np.testing.assert_allclose(r[['ROC_AUC','AP','recall','precision','F1']].astype(float),[.7537670995458011,.35074335806176593,409/572,409/1531,818/(818+1122+163)],rtol=1e-8)
    boot=pd.read_csv(d/'bootstrap_coeficientes.csv')
    assert len(boot)==15 and boot.alerta_estabilidad.sum()==7
    assert np.load(d/'bootstrap_distribuciones.npz')['coef'].shape==(10000,15)
    paired=json.loads((ROOT/'revision_equipo/EVIDENCIA_PAREADA_S3.json').read_text())
    assert paired['B']==2000
    for p in [*paired['imputacion'].values(),paired['clasificacion']]:
        assert p['B_validas']==2000 and p['fallos']==0
        assert all(0<lo<hi for lo,hi in p['IC95'])
    b=t.query("metodo=='S1_S2' and particion=='test' and criterio=='F1_OOF_train'").iloc[0]
    np.testing.assert_allclose(paired['clasificacion']['delta_AUC_AP'],[r.ROC_AUC-b.ROC_AUC,r.AP-b.AP],atol=1e-10)
    e=pd.read_csv(S3/'resultados/imputacion_errores.csv')
    for target,p in paired['imputacion'].items():
        x=e.query("variable==@target and evaluacion=='test_ocultos'").set_index('estrategia')
        np.testing.assert_allclose(p['delta_RMSE_MAE_mediana_menos_OLS'],x.loc['mediana',['RMSE','MAE']].astype(float)-x.loc['regresion',['RMSE','MAE']].astype(float),atol=1e-10)
def main():
    integrity(ROOT);pages,slides,words=document_checks();numeric_checks()
    rel=Path('S3/Sumativa3_Modelamiento_Integrado_V2.ipynb')
    n=nbformat.read(ROOT/rel,4);nbformat.validate(n)
    code=[c for c in n.cells if c.cell_type=='code'];assert len(code)==16
    for c in code:compile(c.source,'s3v2','exec')
    with tempfile.TemporaryDirectory() as t:
        dest=Path(t)/'repo';shutil.copytree(ROOT,dest,ignore=shutil.ignore_patterns('.git','__pycache__','.venv'))
        n=nbformat.read(dest/rel,4)
        NotebookClient(n,timeout=1200,kernel_name='python3',resources={'metadata':{'path':str(dest)}}).execute()
        cells=[c for c in n.cells if c.cell_type=='code']
        assert all(c.execution_count is not None and c.outputs and not any(o.output_type=='error' for o in c.outputs) for c in cells)
        assert sum('image/png' in o.get('data',{}) for c in cells for o in c.outputs)==9
        assert any('seis intervalos positivos' in o.get('text','') for o in cells[-1].outputs)
        integrity(dest)
        out=ROOT/'S3/entrega_v2_ejecutada';out.mkdir(exist_ok=True)
        nbformat.write(n,out/'Sumativa3_Modelamiento_Integrado_V2.ipynb')
        for line in MAN.read_text().splitlines():
            _,p=line.split('  ',1)
            if p!=str(rel):shutil.copy2(ROOT/p,out/Path(p).name)
        for p in ['revision_equipo/DEFENSA_S3_V2.md','revision_equipo/AUDITORIA_FINAL_S3_V2.md','S3/README_V2.md']:
            shutil.copy2(ROOT/p,out/Path(p).name)
        (out/'SHA256_ENTREGA.txt').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in sorted(out.iterdir()) if p.name!='SHA256_ENTREGA.txt'))
    print(f'V2 conforme: siete huellas, {pages} páginas, {slides} diapositivas, guion {words} palabras / 600 s, 16 celdas ejecutadas, 9 figuras, métricas y seis IC pareados.')
if __name__=='__main__':main()

"""Control de cierre de S3; no certifica aprobación personal ni calificación."""
from pathlib import Path
import tempfile, shutil, hashlib, json, re, zipfile
import nbformat
from nbclient import NotebookClient
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[2]
S3=ROOT/'S3'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    for line in (S3/'ENTREGA_FINAL_SHA256.txt').read_text().splitlines():
        h,rel=line.split('  ',1); p=(ROOT/rel).resolve();assert p.is_relative_to(ROOT) and sha(p)==h,rel
    pdf=S3/'informe/Sumativa3_Informe_Final_Plantilla_UNAB.pdf';assert len(PdfReader(pdf).pages)==10
    script=S3/'presentacion/Sumativa3_Guion_10_minutos.pdf';assert len(PdfReader(script).pages)==5
    with zipfile.ZipFile(S3/'presentacion/Sumativa3_Presentacion_10_minutos.pptx') as z:
        assert len([n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)])==10
        assert len([n for n in z.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',n)])==10
        assert z.testzip() is None
    g=json.loads((S3/'presentacion/Guion_10_minutos.json').read_text());assert len(g)==10 and sum(x['seconds'] for x in g)==600
    for person in ('Claudio','Cristian'):assert sum(x['seconds'] for x in g if x['speaker']==person)==300
    rel=Path('S3/Sumativa3_Modelamiento_Integrado.ipynb');n=nbformat.read(ROOT/rel,4);nbformat.validate(n)
    code=[c for c in n.cells if c.cell_type=='code'];assert len(code)==15
    assert all(c.outputs and c.execution_count is not None and all(o.output_type!='error' for o in c.outputs) for c in code)
    assert sum('image/png' in o.get('data',{}) for c in code for o in c.outputs)==9
    for c in code:compile(c.source,'integrado','exec')
    with tempfile.TemporaryDirectory() as t:
        dest=Path(t)/'repo';shutil.copytree(ROOT,dest,ignore=shutil.ignore_patterns('.git','__pycache__','.venv'))
        n=nbformat.read(dest/rel,4);NotebookClient(n,timeout=1200,kernel_name='python3',resources={'metadata':{'path':str(dest)}}).execute()
        cells=[c for c in n.cells if c.cell_type=='code'];assert all(c.execution_count is not None and not any(o.output_type=='error' for o in c.outputs) for c in cells)
        for line in (S3/'ENTREGA_FINAL_SHA256.txt').read_text().splitlines():
            h,rel=line.split('  ',1);assert sha(dest/rel)==h,rel
    print('Cierre: SHA-256, informe 10 páginas, PPTX 10 láminas/notas, guion 600 s y ejecución integrada correcta.')
if __name__=='__main__':main()

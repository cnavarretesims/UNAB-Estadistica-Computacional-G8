"""Control técnico de entrega S2 V5; no certifica revisión personal ni autoría."""
from pathlib import Path
import hashlib,json
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import numpy as np,pandas as pd,nbformat
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1];S1=ROOT/'S1';S2=ROOT/'S2';O=S2/'resultados';D=S1/'datos_preparados'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files={}
for line in (S2/'ENTREGA_SHA256.txt').read_text(encoding='utf-8').splitlines():
 if not line.strip():continue
 sha,name=line.split('  ',1);p=(ROOT/name).resolve()
 assert name not in files and p.is_relative_to(S2.resolve()) and p.is_file() and digest(p)==sha,name
 files[name]=sha
required={'S2/Sumativa2_Informe_V2.pdf','S2/Sumativa2_Informe_V3.pdf','S2/Sumativa2_Informe_V4_Plantilla_UNAB.pdf','S2/Sumativa2_Informe_V4_Plantilla_UNAB.docx','S2/Sumativa2_Informe_V5_Plantilla_UNAB.pdf','S2/Sumativa2_Informe_V5_Plantilla_UNAB.docx','S2/Sumativa2_Simulacion.ipynb','S2/validar_S2.py','S2/reejecutar_S2.py','S2/verificar_entrega.py'}
assert required<=files.keys();assert all(files[p]==sha for p,sha in json.loads((O/'manifest_S2.json').read_text())['archivos'].items())
print(f'Integridad: {len(files)} archivos verificados.')
raw=pd.read_csv(S1/'datos/online_shoppers_intention.csv');prepared=pd.read_csv(D/'online_shoppers_mcar.csv');meta=json.loads((D/'mcar_manifest.json').read_text());assert digest(S1/'datos/online_shoppers_intention.csv')==meta['sha256']
expected=raw.copy();backup=[];rng=np.random.default_rng(meta['seed'])
for col in meta['columns']:
 idx=rng.choice(len(raw),round(len(raw)*meta['fraction']),replace=False);expected.loc[idx,col]=np.nan;backup.extend({'row_index':int(i),'variable':col,'original_value':raw.at[i,col]} for i in idx)
pd.testing.assert_frame_equal(expected,prepared,check_exact=False,rtol=1e-12,atol=1e-12);pd.testing.assert_frame_equal(pd.DataFrame(backup),pd.read_csv(D/'valores_originales_mcar.csv'),check_exact=False,rtol=1e-12,atol=1e-12)
assert len(backup)==2960 and expected[meta['columns']].isna().all(axis=1).sum()==173
print('MCAR: máscara, respaldo e intersección reproducidos.')
def holm(v):
 v=np.asarray(v,dtype=float);idx=np.argsort(v);out=np.empty_like(v);out[idx]=np.minimum(1,np.maximum.accumulate(v[idx]*np.arange(len(v),0,-1)));return out
perm=pd.read_csv(O/'permutacion.csv');np.testing.assert_allclose(holm(perm.p_permutacion),perm.p_Holm_perm,rtol=1e-12)
for _,b in pd.read_csv(O/'robustez_hipotesis.csv').groupby('escenario'):np.testing.assert_allclose(holm(b.p),b.p_Holm,rtol=1e-10,atol=0)
g=raw.groupby('VisitorType').Revenue.agg(['size','sum','mean']);profile=pd.read_csv(D/'perfil_VisitorType.csv').set_index('VisitorType').sort_index();np.testing.assert_array_equal(g['size'],profile.n);np.testing.assert_array_equal(g['sum'],profile.compras);np.testing.assert_allclose(g['mean']*100,profile.conversion_pct,rtol=1e-12)
p=g['mean'].to_numpy();n=g['size'].to_numpy();N=n.sum();mean=n@p;overall=mean/N;mc=pd.read_csv(O/'monte_carlo.csv').set_index('modelo')
for model,sd in [('Composición fija',np.sqrt(np.sum(n*p*(1-p)))),('Composición multinomial',np.sqrt(N*overall*(1-overall)))]:
 row=mc.loc[model];np.testing.assert_allclose([row.media_teorica,row.SD_teorica],[mean,sd],rtol=1e-10);np.testing.assert_allclose(row.MCSE_media,row.SD_compras/np.sqrt(row.B),rtol=1e-10)
sens=pd.read_csv(O/'sensibilidad_MC.csv');delta=g.loc['New_Visitor','mean']-g.loc['Returning_Visitor','mean'];np.testing.assert_allclose(sens.conversion_teorica,overall+sens.transferencia_nuevos_pp/100*delta,rtol=1e-12)
print('Holm, composición, momentos MC y mezcla: OK.')
nb=nbformat.read(S2/'Sumativa2_Simulacion.ipynb',4);nbformat.validate(nb);codes=[c for c in nb.cells if c.cell_type=='code'];assert len(codes)==8 and [c.execution_count for c in codes]==list(range(1,9));outputs=[o for c in codes for o in c.outputs];assert all(c.outputs for c in codes) and all(o.output_type!='error' for o in outputs) and sum('image/png' in o.get('data',{}) for o in outputs)==8
print('Notebook: 8 celdas, 8 gráficos, cero errores guardados.')
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with ZipFile(S2/'Sumativa2_Informe_V5_Plantilla_UNAB.docx') as archive:
 doc=ET.fromstring(archive.read('word/document.xml'));assert any(n.startswith('word/media/') for n in archive.namelist())
txt='\n'.join(''.join(x.itertext()) for x in doc.findall('.//w:t',ns))
labels=['Evaluación Sumativa 2','Validación, Simulación y Métodos de Remuestreo','Información de la evaluación','Índice','Validación de resultados de S1 mediante bootstrap','Validación de pruebas de hipótesis mediante permutación','Evaluación de estabilidad de correlaciones','Simulación Monte Carlo basada en parámetros de S1','Análisis de robustez','Preparación para la Sumativa 3','Bibliografía (APA 7)']
assert all(label in txt for label in labels) and '[Desarrollen aquí]' not in txt and 'asistidas por IA' in txt
pdf=PdfReader(S2/'Sumativa2_Informe_V5_Plantilla_UNAB.pdf');assert len(pdf.pages)==7
text=' '.join(' '.join(p.extract_text().split()) for p in pdf.pages)
assert all(label in text for label in labels) and '12,82 %' in text and '56,74' in text and '52,01 %' in text
print('Plantilla DOCX, PDF de 7 páginas, secciones y cifras V5: OK. Pendiente revisión humana y envío Canvas.')

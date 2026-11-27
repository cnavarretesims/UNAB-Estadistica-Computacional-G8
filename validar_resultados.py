"""Independent numerical regression checks for the fixed S1 dataset and report."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from scipy import stats

root = Path(__file__).resolve().parent
out = root / 'datos_preparados'
# Preflight: avoid a misleading pandas traceback if a prerequisite step was omitted.
raw_path = root / 'datos' / 'online_shoppers_intention.csv'
if not raw_path.is_file():
    raise SystemExit('Falta el CSV original. Ejecutar primero: python obtener_datos.py')
required = [
    'online_shoppers_mcar.csv', 'descriptiva_numerica.csv',
    'frecuencias_categoricas.csv', 'intervalos_docente.csv',
    'resultados_inferencia.csv', 'registro_reproducibilidad.json',
]
missing = [name for name in required if not (out / name).is_file()]
if missing:
    raise SystemExit(
        'Faltan resultados del notebook: ' + ', '.join(missing)
        + '. Ejecutar primero: python validar_notebook.py; '
          'después: python validar_resultados.py.'
    )
raw = pd.read_csv(raw_path)
df = pd.read_csv(out / 'online_shoppers_mcar.csv')
assert raw.shape == df.shape == (12330, 18)
assert int(df.Revenue.sum()) == 1908
assert raw.duplicated().sum() == 125
assert not raw.isna().any().any()
np.testing.assert_array_equal(df.Revenue, raw.Revenue)
cols = ['ProductRelated_Duration', 'BounceRates']
assert df.isna().sum().to_dict() == {c: 1480 if c in cols else 0 for c in df.columns}
# Compare saved tables to calculations from the prepared data, not to hard-coded p-value decisions.
desc = pd.read_csv(out / 'descriptiva_numerica.csv', index_col=0)
for c in desc.index:
    x = df[c].dropna().to_numpy()
    np.testing.assert_allclose(desc.loc[c, ['count','mean','std','min','50%','max']].astype(float), [len(x), x.mean(), x.std(ddof=1), x.min(), np.median(x), x.max()], rtol=1e-10, atol=1e-12)
freq = pd.read_csv(out / 'frecuencias_categoricas.csv', dtype={'categoria':str})
for c, t in freq.groupby('variable'):
    counts = df[c].astype(str).value_counts()
    assert set(t.categoria) == set(counts.index)
    np.testing.assert_array_equal(t.n, t.categoria.map(counts))
    np.testing.assert_allclose(t.porcentaje, 100*t.n/len(df))
ic = pd.read_csv(out / 'intervalos_docente.csv').set_index('variable')
for c in ic.index:
    x = df[c].dropna().to_numpy(dtype=float)
    m = x.mean()
    se = np.sqrt(m*(1-m)/len(x)) if c == 'Revenue' else x.std(ddof=1)/np.sqrt(len(x))
    np.testing.assert_allclose(ic.loc[c,['estimacion','IC95_inf','IC95_sup']].astype(float), [m,m-1.959963984540054*se,m+1.959963984540054*se], rtol=1e-10, atol=1e-12)
res = pd.read_csv(out / 'resultados_inferencia.csv').set_index('variable')
for c in cols:
    a,b = (df.loc[df.Revenue == y,c].dropna().to_numpy() for y in [True,False])
    u,v = a.var(ddof=1)/len(a),b.var(ddof=1)/len(b)
    t = (a.mean()-b.mean())/np.sqrt(u+v)
    gl = (u+v)**2/(u*u/(len(a)-1)+v*v/(len(b)-1))
    np.testing.assert_allclose(res.loc[c,['estadistico','gl','diferencia_medias']].astype(float), [t,gl,a.mean()-b.mean()], rtol=1e-10)
    np.testing.assert_allclose(res.loc[c,'p'], 2*stats.t.sf(abs(t),gl), rtol=1e-8, atol=0)
tab = pd.crosstab(df.VisitorType, df.Revenue).to_numpy()
expected = np.outer(tab.sum(axis=1),tab.sum(axis=0))/tab.sum()
chi = ((tab-expected)**2/expected).sum()
np.testing.assert_allclose(res.loc['VisitorType',['estadistico','p','efecto']].astype(float),[chi,stats.chi2.sf(chi,2),np.sqrt(chi/tab.sum())],rtol=1e-9,atol=0)
ordered=res.p.sort_values(); adjusted=np.minimum(1,np.maximum.accumulate(ordered.to_numpy()*np.arange(len(ordered),0,-1)))
np.testing.assert_allclose(res.loc[ordered.index,'p_Holm'],adjusted,rtol=1e-8,atol=0)
np.testing.assert_array_equal(res.rechazar_H0, res.p_Holm < .05)
# Reference values printed in the report, checked to the displayed precision.
np.testing.assert_allclose(ic.estimacion.to_numpy(), [1194.5662227032963,.02211585775290323,31.731467964314678,.15474452554744525], rtol=1e-10)
assert len(list((root/'figuras').glob('grafico_*.png'))) == 15
manifest=json.loads((out/'registro_reproducibilidad.json').read_text())
for name, digest in manifest['archivos'].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest() == digest, name
print('Auditoría independiente: estructura, faltantes, descriptiva, frecuencias, IC, contrastes, Holm, cifras de referencia, 15 figuras e integridad: OK.')

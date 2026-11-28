"""Formativa 1: reproducir la exploración del CSV original, sin máscara MCAR."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent
raw = ROOT / 'datos' / 'online_shoppers_intention.csv'
if not raw.is_file():
    raise SystemExit('Ejecutar primero: python obtener_datos.py')
assert hashlib.sha256(raw.read_bytes()).hexdigest() == 'b3055ee355f59134d851d32641183cb4a8b45def7124d2f50442a042f358e0d9'
df = pd.read_csv(raw)
assert df.shape == (12330, 18) and not df.isna().any().any()
assert int(df.Revenue.sum()) == 1908 and int(df.duplicated().sum()) == 125
num = ['Administrative', 'Administrative_Duration', 'Informational', 'Informational_Duration', 'ProductRelated', 'ProductRelated_Duration', 'BounceRates', 'ExitRates', 'PageValues', 'SpecialDay']
cat = ['Month', 'OperatingSystems', 'Browser', 'Region', 'TrafficType', 'VisitorType', 'Weekend', 'Revenue']
assert set(num + cat) == set(df.columns)
out = ROOT / 'evidencia' / 'formativa1'
out.mkdir(parents=True, exist_ok=True)
desc = df[num].describe().T
assert (desc['count'] == len(df)).all()
desc['RIC'] = desc['75%'] - desc['25%']
desc.to_csv(out / 'descriptiva.csv')
rows = []
for col in cat:
    for value, n in df[col].value_counts().items():
        rows.append((col, str(value), int(n), 100*n/len(df)))
pd.DataFrame(rows, columns=['variable', 'categoria', 'n', 'porcentaje']).to_csv(out / 'frecuencias.csv', index=False)
corr = df[num].corr(method='spearman')
corr.to_csv(out / 'spearman.csv')
tab = pd.crosstab(df.VisitorType, df.Revenue)
tab.to_csv(out / 'visitantes_compra.csv')
z = stats.norm.ppf(.975)
ci = []
for col in ['ProductRelated_Duration', 'BounceRates', 'ProductRelated', 'Revenue']:
    x = df[col].astype(float)
    m = x.mean()
    se = np.sqrt(m*(1-m)/len(x)) if col == 'Revenue' else x.std(ddof=1)/np.sqrt(len(x))
    ci.append((col, len(x), m, m-z*se, m+z*se))
intervals = pd.DataFrame(ci, columns=['variable', 'n', 'estimacion', 'IC95_inf', 'IC95_sup'])
intervals.to_csv(out / 'intervalos.csv', index=False)
np.testing.assert_allclose(intervals.estimacion, [1194.7462199688268, .02219138047072182, 31.731467964314678, .15474452554744525], rtol=1e-10)
rows = []
for col in ['ProductRelated_Duration', 'BounceRates']:
    a, b = df.loc[df.Revenue, col], df.loc[~df.Revenue, col]
    t = stats.ttest_ind(a, b, equal_var=False)
    rows.append((col, t.statistic, t.df, t.pvalue, a.mean()-b.mean()))
chi = stats.chi2_contingency(tab)
assert chi.expected_freq.min() > 5
rows.append(('VisitorType', chi.statistic, chi.dof, chi.pvalue, np.sqrt(chi.statistic/len(df))))
res = pd.DataFrame(rows, columns=['variable', 'estadistico', 'gl', 'p', 'magnitud'])
ordered = res.p.sort_values()
res.loc[ordered.index, 'p_Holm'] = np.minimum(1, np.maximum.accumulate(ordered.to_numpy()*np.arange(3, 0, -1)))
res['rechazar_H0'] = res.p_Holm < .05
assert res.rechazar_H0.all()
np.testing.assert_allclose(res.estadistico, [14.446988997552614, -34.84635983271681, 135.2519228192047], rtol=1e-9)
res.to_csv(out / 'contrastes.csv', index=False)
(out / 'resumen.json').write_text(json.dumps({'fase': 1, 'datos': 'original sin MCAR', 'filas': len(df), 'variables': len(df.columns), 'compras': int(df.Revenue.sum()), 'faltantes': int(df.isna().sum().sum()), 'filas_adicionales_identicas': int(df.duplicated().sum()), 'min_esperado_pearson': float(chi.expected_freq.min()), 'sha256': hashlib.sha256(raw.read_bytes()).hexdigest()}, indent=2), encoding='utf-8')
print('Formativa 1: datos originales, descriptiva, frecuencias, Spearman, IC y contrastes Holm verificados.')

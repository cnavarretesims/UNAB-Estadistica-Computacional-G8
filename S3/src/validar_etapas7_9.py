"""Validación de avance. Reejecuta sin sobrescribir evidencia y verifica métricas/coeficientes.
No equivale a aprobación personal ni a evaluación del test.
"""
import json, hashlib
import numpy as np
import pandas as pd
import nbformat
from scipy.special import expit, log_expit
from datos_modelamiento import ROOT, OUT, MASK, load_data, load_split
from modelos_etapas7_9 import OUT7, POOL, run, prep_imputation, transform_pair, design

def verify():
    m=json.loads((OUT7/'manifest.json').read_text(encoding='utf-8'))
    for path,sha in m['archivos'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha,path
    df=load_data();split,_=load_split(df);st=split.query("particion=='train'");train=df.loc[st.row_id];assert len(train)==8631 and train.Revenue.sum()==1336
    assert split.groupby('grupo').particion.nunique().max()==1 and st.groupby('grupo').fold_train.nunique().max()==1
    tabs,decision=run(write=False)
    expected=json.loads((OUT7/'decisiones.json').read_text(encoding='utf-8'))
    assert decision['imputacion']['estrategia']==expected['imputacion']['estrategia'] and decision['modelos']['modelo_3']==expected['modelos']['modelo_3']
    for name,tab in tabs.items():
        saved=pd.read_csv(OUT7/(name+'.csv'))
        if 'variables' in saved: saved['variables']=saved['variables'].fillna('')
        pd.testing.assert_frame_equal(saved,tab,check_dtype=False,check_exact=False,rtol=1e-7,atol=1e-9)
    f,_=prep_imputation(train,train,decision['imputacion']['estrategia']);x,_,g,_=transform_pair(f,f)
    y=f.Revenue.astype(int).to_numpy();assert len(f)==8631 and not set(POOL)&{'PageValues','Revenue'}
    for _,r in tabs['modelos_resumen'].iterrows():
        spec=r.variables.split(';');co=tabs['modelos_coeficientes'].query('metodo==@r.metodo');X=design(x,spec,g);assert list(X.columns)==list(co.termino)
        z=X.to_numpy()@co.coef.to_numpy();ll=np.sum(y*log_expit(z)+(1-y)*log_expit(-z));k=X.shape[1]
        np.testing.assert_allclose([ll,-2*ll+2*k,-2*ll+np.log(len(y))*k],[r.logLik,r.AIC,r.BIC],rtol=1e-10)
        np.testing.assert_allclose(np.exp(co.coef),co.OR,rtol=1e-12);assert np.isfinite(expit(z)).all()
    cov=tabs['comparacion_cobertura'].set_index('estrategia');assert list(cov.n_train)==[6705,8631,8631]
    assert set(tabs['modelos_resumen'].metodo)=={'S1_S2','stepwise','AIC','BIC'}
    assert (tabs['modelos_folds'].groupby('metodo').fold.nunique()==5).all()
    assert tabs['diagnostico_residuos'].converge.all()
    n=nbformat.read(ROOT/'S3/Avance_Etapas7_9.ipynb',4);nbformat.validate(n)
    cells=[c for c in n.cells if c.cell_type=='code'];assert all(c.execution_count is not None and c.outputs and all(o.output_type!='error' for o in c.outputs) for c in cells)
    print('Integridad, cinco folds, reejecución de tablas, log-verosimilitud binomial, AIC/BIC, OR y notebook: OK. Test no utilizado para ajustar.')
if __name__=='__main__':verify()

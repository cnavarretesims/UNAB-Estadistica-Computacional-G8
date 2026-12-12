"""Evidencia adicional S3: comparaciones pareadas, sin ajustar modelos ni seleccionar por test."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.metrics import roc_auc_score, average_precision_score
import modelos_etapas10_12 as a
from datos_modelamiento import DATA

B=2000
SEED=20261212

def paired(groups, score):
    rng=np.random.default_rng(SEED)
    _,inv=np.unique(np.asarray(groups),return_inverse=True)
    blocks=[np.flatnonzero(inv==i) for i in range(inv.max()+1)]
    values=[]; failed=0
    for _ in range(B):
        ids=np.concatenate([blocks[i] for i in rng.integers(0,len(blocks),len(blocks))])
        val=score(ids)
        if val is None: failed+=1
        else: values.append(val)
    assert len(values)>=.99*B
    vals=np.asarray(values)
    return dict(B_validas=len(vals),fallos=failed,IC95=np.quantile(vals,[.025,.975],axis=0).T.tolist())

def main():
    df=a.load_data(); s,_=a.load_split(df); s=s.set_index('row_id')
    tr=df.loc[s.particion=='train']; te=df.loc[s.particion=='test']
    assert (len(tr),len(te))==(8631,3699)
    assert not set(s.loc[tr.index,'grupo'])&set(s.loc[te.index,'grupo'])
    # Predicciones OLS previamente congeladas; respaldo MCAR solo para evaluar.
    pred=pd.read_csv(a.OUT/'imputacion_predicciones.csv')
    truth=pd.read_csv(DATA/'valores_originales_mcar.csv')
    result={'semilla':SEED,'B':B,'alcance':'Comparación retrospectiva condicional a ajustes congelados; test ya explorado, no confirmación externa ni selección.','imputacion':{},'clasificacion':{}}
    for target in a.MASK:
        p=pred[(pred.variable==target)&(pred.particion=='test')].set_index('row_id')
        y=truth[truth.variable==target].set_index('row_index').loc[p.index,'original_value'].to_numpy()
        q=p.imputacion_acotada.to_numpy(); med=float(tr[target].median())
        assert set(p.index)==set(te.index[te[target].isna()])
        e0=y-med; e1=y-q
        def score(ids):
            return [np.sqrt(np.mean(e0[ids]**2))-np.sqrt(np.mean(e1[ids]**2)),np.mean(abs(e0[ids]))-np.mean(abs(e1[ids]))]
        result['imputacion'][target]={'n':len(y),'delta_RMSE_MAE_mediana_menos_OLS':score(np.arange(len(y))),**paired(s.loc[p.index,'grupo'],score)}
    dec=json.loads((a.DEST/'decision_congelada.json').read_text())
    assert dec['modelo_final']=='BIC' and dec['test_usado_para_seleccion'] is False
    meta=dec['preprocesamiento']; co=pd.read_csv(a.DEST/'coeficientes.csv')
    models=pd.read_csv(a.DEST/'modelos_revisados.csv').set_index('metodo')
    _,v=a.old.prep_imputation(tr,te,'regresion')
    assert v.index.equals(te.index)
    y=te.Revenue.astype(int).to_numpy()
    probabilities={}
    for method in ['S1_S2','BIC']:
        spec=models.loc[method,'variables'].split(';')
        X=a.design(v,meta,spec); c=co[co.metodo==method]
        assert list(X.columns)==c.termino.tolist()
        probabilities[method]=expit(X.to_numpy()@c.coef.to_numpy())
    p0,p1=probabilities['S1_S2'],probabilities['BIC']
    def score(ids):
        yy=y[ids]
        if np.unique(yy).size<2:return None
        return [roc_auc_score(yy,p1[ids])-roc_auc_score(yy,p0[ids]),average_precision_score(yy,p1[ids])-average_precision_score(yy,p0[ids])]
    result['clasificacion']={'comparacion':'BIC menos S1/S2; mismo test y mismas sesiones','n':len(y),'delta_AUC_AP':score(np.arange(len(y))),**paired(s.loc[te.index,'grupo'],score)}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    out=a.ROOT/'revision_equipo'/'EVIDENCIA_PAREADA_S3.json'
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()

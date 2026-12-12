"""Auditoría numérica y reejecución aislada de las actividades 4–6."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil,json
import nbformat,numpy as np,pandas as pd
from nbclient import NotebookClient
from sklearn.metrics import roc_auc_score,average_precision_score
from datos_modelamiento import ROOT,DATA,MASK,load_data,load_split,sha,read_json
from formativa_modelo import fit_logit,choose_threshold,predict_logit
from imputacion_lineal import PREDICTORS,BOUNDS

# AUC/AP son sensibles a empates numéricos; margen absoluto de una millonésima.
# Las métricas derivadas de conteos y Brier mantienen tolerancia estricta.
def assert_metric_vector(actual, expected):
    actual=np.asarray(actual,float); expected=np.asarray(expected,float)
    np.testing.assert_allclose(actual[[0,1,2,3,6]],expected[[0,1,2,3,6]],rtol=1e-9,atol=1e-10)
    np.testing.assert_allclose(actual[4:6],expected[4:6],rtol=0,atol=1e-6)
    print('Delta máximo AUC/AP:',float(np.max(np.abs(actual[4:6]-expected[4:6]))))

def assert_tables(actual, expected, **kwargs):
    rank=[c for c in actual.columns if c in {'ROC_AUC','PR_AUC_AP','AP','ROC_AUC_OOF','AP_OOF'}]
    for c in rank:
        np.testing.assert_allclose(actual[c],expected[c],rtol=0,atol=1e-6,equal_nan=True)
    pd.testing.assert_frame_equal(actual.drop(columns=rank),expected.drop(columns=rank),**kwargs)

def verify():
    df=load_data(); split,meta=load_split(df)
    tr=df.loc[split.particion=='train']; te=df.loc[split.particion=='test']; y=te.Revenue.astype(int).to_numpy()
    assert (len(tr),len(te),int(tr.Revenue.sum()),int(te.Revenue.sum()))==(8631,3699,1336,572)
    assert split.grupo.nunique()==12157 and split.groupby('grupo').particion.nunique().max()==1
    assert split.loc[split.particion=='train'].groupby('grupo').fold_train.nunique().max()==1
    f2=ROOT/'Formativa2/resultados'; s3=ROOT/'S3/resultados'
    fit,x,m=fit_logit(tr); t,oof_f1,oof=choose_threshold(df,split)
    np.testing.assert_allclose(fit[0].statistics_,tr[MASK].median().values)
    co=pd.read_csv(f2/'f2_coeficientes.csv'); np.testing.assert_allclose(co.coef,m.params,rtol=1e-9,atol=1e-11);np.testing.assert_allclose(co.OR,np.exp(co.coef),rtol=1e-12)
    cfg=read_json(f2/'f2_umbral.json');np.testing.assert_allclose([cfg['umbral_F1_OOF_train'],cfg['F1_OOF_train']],[t,oof_f1],rtol=1e-10)
    # Perturbar etiquetas y valores del test; los ajustes de train y umbral deben permanecer iguales.
    altered=df.copy();altered.loc[te.index,'Revenue']=~te.Revenue;altered.loc[te.index,'BounceRates']=.99
    t2,f2_oof,oof2=choose_threshold(altered,split);np.testing.assert_allclose([t2,f2_oof],[t,oof_f1]);np.testing.assert_allclose(oof,oof2)
    for _,row in pd.read_csv(f2/'f2_metricas.csv').iterrows():
        d=tr if row.particion=='train' else te; yy=d.Revenue.astype(int).to_numpy();p=predict_logit(d,fit,m); z=(p>=row.umbral).astype(int)
        tn=int(np.sum((yy==0)&(z==0)));fp=int(np.sum((yy==0)&(z==1)));fn=int(np.sum((yy==1)&(z==0)));tp=int(np.sum((yy==1)&(z==1)))
        assert (tn,fp,fn,tp)==(row.TN,row.FP,row.FN,row.TP)
        expect=[(tn+tp)/len(d),tp/max(tp+fp,1),tp/max(tp+fn,1),2*tp/max(2*tp+fp+fn,1),roc_auc_score(yy,p),average_precision_score(yy,p),np.mean((yy-p)**2)]
        assert_metric_vector(expect,row[['accuracy','precision','recall','F1','ROC_AUC','PR_AUC_AP','Brier']].to_numpy(float))
    print('Partición, separación de grupos, mediana train, invariancia al test, OR, umbral OOF y métricas F2: OK.')
    # Recalcular OLS independientemente mediante mínimos cuadrados NumPy, sin statsmodels.
    pred=pd.read_csv(s3/'imputacion_predicciones.csv');coef=pd.read_csv(s3/'imputacion_coeficientes.csv');err=pd.read_csv(s3/'imputacion_errores.csv')
    assert len(pred)==2960 and not pred.duplicated(['row_id','variable']).any()
    backup=pd.read_csv(DATA/'valores_originales_mcar.csv')
    for target,cols in PREDICTORS.items():
        assert 3<=len(cols)<=5 and not set(cols)&set(MASK+['Revenue','PageValues'])
        obs=tr[target].notna(); a=tr.loc[obs,cols].to_numpy(float);x=np.c_[np.ones(len(a)),a];beta=np.linalg.lstsq(x,tr.loc[obs,target].to_numpy(),rcond=None)[0]
        np.testing.assert_allclose(beta,coef.loc[coef.variable==target,'coef'],rtol=1e-8,atol=1e-9)
        p=pred.loc[pred.variable==target].set_index('row_id');assert set(p.index)==set(df.index[df[target].isna()]);assert len(p)==1480
        raw=np.c_[np.ones(len(p)),df.loc[p.index,cols].to_numpy(float)]@beta
        np.testing.assert_allclose(raw,p.estimacion_OLS,rtol=1e-8,atol=1e-8);np.testing.assert_allclose(np.clip(raw,*BOUNDS[target]),p.imputacion_acotada,rtol=1e-8,atol=1e-8)
        pp=p.loc[p.particion=='test'];truth=backup.loc[backup.variable==target].set_index('row_index').loc[pp.index,'original_value'].to_numpy();r=err.query("variable==@target and evaluacion=='test_ocultos' and estrategia=='regresion'").iloc[0];d=truth-pp.imputacion_acotada.to_numpy()
        np.testing.assert_allclose([len(truth),abs(d).mean(),np.sqrt(np.mean(d*d)),1-np.sum(d*d)/np.sum((truth-truth.mean())**2)],[r.n,r.MAE,r.RMSE,r.R2],rtol=1e-10)
    print('OLS independiente, correspondencia exacta de faltantes, límites y error de reconstrucción test: OK.')
    manifest=read_json(s3/'manifest_etapas4_6.json')
    for path,digest in manifest['archivos'].items(): assert sha(ROOT/path)==digest,path
    print('Huellas etapas 4–6:',len(manifest['archivos']))

def reproduce():
    with TemporaryDirectory() as tmp:
        dest=Path(tmp)
        for name in ['S1','S2','S3','Formativa2']:
            shutil.copytree(ROOT/name,dest/name,ignore=shutil.ignore_patterns('__pycache__'))
        for path,n_fig in [('Formativa2/Formativa2_Modelamiento.ipynb',2),('S3/Sumativa3_Modelamiento_Maestro.ipynb',3)]:
            n=nbformat.read(dest/path,4);nbformat.validate(n)
            cells=[c for c in n.cells if c.cell_type=='code'];assert [c.execution_count for c in cells]==list(range(1,len(cells)+1));assert all(c.outputs and all(o.output_type!='error' for o in c.outputs) for c in cells)
            assert sum('image/png' in o.get('data',{}) for c in cells for o in c.outputs)==n_fig
            NotebookClient(n,timeout=240,kernel_name='python3',resources={'metadata':{'path':str(dest)}}).execute()
            assert all(o.output_type!='error' for c in n.cells if c.cell_type=='code' for o in c.outputs)
            print('Reejecución aislada:',path,'OK')
        for folder,pattern in [('Formativa2/resultados','f2_*.csv'),('S3/resultados','imputacion_*.csv')]:
            for path in sorted((ROOT/folder).glob(pattern)):
                assert_tables(pd.read_csv(path),pd.read_csv(dest/folder/path.name),check_exact=False,rtol=1e-8,atol=1e-10)
        a=read_json(ROOT/'Formativa2/resultados/f2_umbral.json');b=read_json(dest/'Formativa2/resultados/f2_umbral.json');assert a.keys()==b.keys()
        for k in a:
            if isinstance(a[k],float):np.testing.assert_allclose(a[k],b[k],rtol=1e-8,atol=1e-10)
            else:assert a[k]==b[k]
    print('Todos los CSV y configuración regenerados coinciden; no se sobrescriben los entregables.')

if __name__=='__main__':verify();reproduce()

"""Control independiente de etapas 10–12, con reejecución completa opcional.
No modifica entregables; verifica integridad, métricas, OR, bootstrap y selección previa al test.
"""
import argparse,json,hashlib
import numpy as np,pandas as pd,statsmodels.api as sm,nbformat
from scipy.special import expit
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss
import modelos_etapas10_12 as a
D=a.DEST;R=a.ROOT

def table(name):return pd.read_csv(D/(name+('.csv.gz' if name=='curvas_ROC' else '.csv')))
def read(name):return json.loads((D/name).read_text(encoding='utf-8'))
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

def validate(reproduce=False):
    df=a.load_data();s,_=a.load_split(df);st=s[s.particion=='train'];tr=df.loc[st.row_id];te=df.loc[s.loc[s.particion=='test','row_id']];assert len(tr)==8631 and len(te)==3699 and int(te.Revenue.sum())==572
    assert not set(st.grupo)&set(s.loc[s.particion=='test','grupo']);assert st.groupby('grupo').fold_train.nunique().max()==1
    dec=read('decision_congelada.json');assert dec['test_usado_para_seleccion'] is False;meta=dec['preprocesamiento'];spec=dec['especificacion'];res=table('modelos_revisados');r=res.set_index('metodo');ic='BIC' if r.loc['BIC','AP_OOF']>=r.loc['AIC','AP_OOF']-a.TOL else 'AIC';assert dec['representante_IC']==ic
    valid=res[res.metodo.isin(['S1_S2','stepwise',ic])&~res.separacion_sin10&(res.VIF_max<10)];win=valid[valid.AP_OOF>=valid.AP_OOF.max()-a.TOL].sort_values(['k','AP_OOF','metodo'],ascending=[True,False,True]).iloc[0];assert win.metodo==dec['modelo_final'];assert not {'PageValues','Revenue'}&set(spec)
    f,v=a.old.prep_imputation(tr,te,'regresion');co=table('coeficientes');metrics=table('desempeno')
    for method,row in r.iterrows():
        sp=row.variables.split(';');c=co[co.metodo==method];m,X=a.fit(f,meta,sp);assert list(c.termino)==list(X.columns);np.testing.assert_allclose(c.coef,m.params,rtol=1e-7,atol=1e-8);np.testing.assert_allclose(c.OR,np.exp(c.coef),rtol=1e-10)
        eta=X.to_numpy()@c.coef.to_numpy();ll=np.sum(f.Revenue.astype(int).to_numpy()*eta-np.logaddexp(0,eta));k=len(c);np.testing.assert_allclose([ll,-2*ll+2*k,-2*ll+np.log(len(f))*k],[row.logLik,row.AIC,row.BIC],rtol=1e-9)
        for part,d in [('train',f),('test',v)]:
            y=d.Revenue.astype(int).to_numpy();p=expit(a.design(d,meta,sp).to_numpy()@c.coef.to_numpy());
            for _,rr in metrics[(metrics.metodo==method)&(metrics.particion==part)].iterrows():
                z=p>=rr.umbral;tn=int(((y==0)&~z).sum());fp=int(((y==0)&z).sum());fn=int(((y==1)&~z).sum());tp=int(((y==1)&z).sum());assert (tn,fp,fn,tp)==tuple(rr[['TN','FP','FN','TP']]);assert_metric_vector([(tn+tp)/len(y),tp/max(1,tp+fp),tp/max(1,tp+fn),2*tp/max(1,2*tp+fp+fn),roc_auc_score(y,p),average_precision_score(y,p),brier_score_loss(y,p)],rr[['accuracy','precision','recall','F1','ROC_AUC','AP','Brier']].to_numpy(float))
    print('Selección train, verosimilitud, AIC/BIC, coeficientes, OR y matrices/indicadores recalculados: OK.')
    info=read('bootstrap_manifest.json');z=np.load(D/'bootstrap_distribuciones.npz');dist=z['coef'];b=table('bootstrap_coeficientes');assert dist.shape==(10000,len(b)) and np.isfinite(dist).all();assert list(z['terminos'])==b.termino.tolist();assert info['intentos']==info['B_validas']+sum(info['fallos'].values());assert info['n_grupos_train']==st.grupo.nunique();assert info['seed']==a.SEED
    np.testing.assert_allclose(np.quantile(dist,[.025,.975],axis=0).T,b[['IC95_boot_inf','IC95_boot_sup']],rtol=1e-10,atol=1e-12);np.testing.assert_allclose(np.exp(b[['IC95_boot_inf','IC95_boot_sup']].to_numpy()),b[['OR_boot_inf','OR_boot_sup']],rtol=1e-10)
    # Contraste independiente con filas de grupos materializadas y statsmodels, no Newton ponderado.
    inv=pd.factorize(st.grupo,sort=True)[0];ng=len(np.unique(inv));rng=np.random.default_rng(a.SEED)
    assert not info['fallos'],'Si hay fallos, alinear intentos antes de comprobar réplicas'
    for j in range(3):
        count=np.bincount(rng.integers(0,ng,size=ng),minlength=ng);ids=np.repeat(np.arange(len(tr)),count[inv]);sample=tr.iloc[ids].reset_index(drop=True);ff,_=a.old.prep_imputation(sample,sample,'regresion');m,X=a.fit(ff,meta,spec);np.testing.assert_allclose(m.params,dist[j],rtol=1e-5,atol=1e-6)
    print('10.000 réplicas, IC percentil, OR y tres réplicas materializadas independientes: OK.')
    impact=table('impacto_imputacion');common=impact[impact.alcance=='comun_completo'];assert common.n.eq(2838).all();assert impact.loc[(impact.alcance=='disponible')&(impact.estrategia=='eliminacion'),'n'].eq(2838).all();assert impact.loc[(impact.alcance=='disponible')&(impact.estrategia!='eliminacion'),'n'].eq(3699).all()
    icf=table('impacto_coeficientes');common_ids=te.index[te[a.MASK].notna().all(axis=1)]
    for strategy in a.old.STRATEGIES:
        ff,vv=a.old.prep_imputation(tr,te,strategy);m,X=a.fit(ff,meta,spec);c=icf[icf.estrategia==strategy];np.testing.assert_allclose(m.params,c.coef,rtol=1e-7,atol=1e-8);p=m.predict(a.design(vv,meta,spec))
        for _,rr in impact[impact.estrategia==strategy].iterrows():
            ids=vv.index if rr.alcance=='disponible' else common_ids;calc=a.metrics(te.loc[ids,'Revenue'],p.loc[ids],rr.umbral);assert all(np.isclose(calc[k],rr[k],rtol=0 if k in {'ROC_AUC','AP'} else 1e-8,atol=1e-6 if k in {'ROC_AUC','AP'} else 1e-10) for k in calc)
    m,X=a.fit(f,meta,spec);ct=a.contrasts(f,meta,spec,m,X,dist);pd.testing.assert_frame_equal(ct,table('contrastes_no_lineales'),check_exact=False,rtol=1e-8,atol=1e-10)
    print('Comparación de imputaciones, cobertura, mismos casos y contrastes no lineales: OK.')
    manifest=read('manifest.json');assert all(a.sha(R/p)==h for p,h in manifest['archivos'].items());nb=nbformat.read(R/'S3/Avance_Etapas10_12.ipynb',4);nbformat.validate(nb);cells=[c for c in nb.cells if c.cell_type=='code'];assert all(c.execution_count is not None and c.outputs and all(o.output_type!='error' for o in c.outputs) for c in cells);print('Huellas y notebook ejecutado: OK.')
    if reproduce:
        tables,d,d2,info2=a.run(write=False);assert d['modelo_final']==dec['modelo_final'] and d['especificacion']==dec['especificacion'];assert info2==info;np.testing.assert_allclose(d2,dist,rtol=1e-7,atol=1e-8)
        for name,t in tables.items():
            if name=='curvas_ROC':continue # AUC y curvas verificadas por predicciones; puntos empatados pueden variar con redondeos BLAS.
            assert_tables(t.replace('',np.nan),table(name),check_dtype=False,check_exact=False,rtol=1e-7,atol=1e-8)
        print('Reejecución completa: distribuciones y tablas numéricas equivalentes.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reproduce',action='store_true');validate(p.parse_args().reproduce)

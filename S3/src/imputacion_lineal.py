"""Imputación OLS y diagnóstico; el respaldo MCAR solo se abre después de congelar los ajustes."""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan, linear_reset
from statsmodels.stats.outliers_influence import variance_inflation_factor
from scipy.stats import spearmanr
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from datos_modelamiento import ROOT, DATA, MASK, load_data, load_split

# Especificaciones fijadas a partir de la matriz histórica y la evidencia S2; no se eligen por test.
PREDICTORS={
    'ProductRelated_Duration':['ProductRelated','ExitRates','Administrative_Duration','Informational_Duration'],
    'BounceRates':['ExitRates','Administrative_Duration','SpecialDay'],
}
BOUNDS={'ProductRelated_Duration':(0,np.inf),'BounceRates':(0,1)}

def design(df, cols):
    return sm.add_constant(df[cols].astype(float),has_constant='add')

def fit_one(train,target,cols):
    observed=train[target].notna()
    assert train[cols].notna().all().all() and observed.sum()>len(cols)+1
    assert not set(cols)&set(MASK+['Revenue','PageValues'])
    return sm.OLS(train.loc[observed,target].astype(float),design(train.loc[observed],cols)).fit()

def predict_one(model,df,target,cols):
    return np.clip(np.asarray(model.predict(design(df,cols))),*BOUNDS[target])

def scores(y,p):
    y,p=np.asarray(y,dtype=float),np.asarray(p,dtype=float)
    assert len(y)>1 and np.isfinite(y).all() and np.isfinite(p).all()
    return {'n':len(y),'MAE':mean_absolute_error(y,p),'RMSE':np.sqrt(mean_squared_error(y,p)),'R2':r2_score(y,p)}

def run_imputation(df,split):
    train_ids=split.loc[split.particion=='train','row_id'].to_numpy(); test_ids=split.loc[split.particion=='test','row_id'].to_numpy()
    train=df.loc[train_ids]; test=df.loc[test_ids]
    fitted={}; pred={}; cvrows=[]; coef=[]; diag=[]; vif=[]; associations=[]; predicted=[]; cv_predictions={}
    imputed=df.copy()
    for target,cols in PREDICTORS.items():
        # S1 matriz Spearman histórica: mismos casos disponibles. No se usa para ajustar OLS.
        for col in cols:
            a=df[[target,col]].dropna(); b=train[[target,col]].dropna()
            associations.append({'variable':target,'predictor':col,'rho_S1_reconstruida':spearmanr(a[target],a[col]).statistic,'rho_train':spearmanr(b[target],b[col]).statistic})
        # Los cinco folds agrupan coincidencias; cada modelo y mediana se ajusta exclusivamente en su fold de ajuste.
        fold_preds=[]
        for k in range(5):
            idx_fit=split.loc[(split.particion=='train')&(split.fold_train!=k),'row_id']; idx_val=split.loc[split.fold_train==k,'row_id']
            dfit=df.loc[idx_fit]; val=df.loc[idx_val]; model=fit_one(dfit,target,cols)
            p=predict_one(model,val,target,cols); med=float(dfit[target].median())
            frame=pd.DataFrame({'row_id':val.index,'fold':k,'observado':val[target].notna().to_numpy(),'regresion':p,'mediana':med}); fold_preds.append(frame)
            obs=val[target].notna().to_numpy()
            for method,prediction in [('regresion',p[obs]),('mediana',np.full(obs.sum(),med))]:
                cvrows.append({'variable':target,'fold':k,'estrategia':method,**scores(val.loc[obs,target],prediction)})
        cvp=pd.concat(fold_preds,ignore_index=True).sort_values('row_id'); cv_predictions[target]=cvp
        obs=cvp.observado.to_numpy()
        for method in ['regresion','mediana']:
            cvrows.append({'variable':target,'fold':'OOF_total','estrategia':method,**scores(df.loc[cvp.loc[obs,'row_id'],target],cvp.loc[obs,method])})
        model=fit_one(train,target,cols); fitted[target]=model
        rob=model.get_robustcov_results(cov_type='HC3'); ci=model.conf_int(); robustci=rob.conf_int()
        for j,name in enumerate(model.params.index):
            coef.append({'variable':target,'termino':name,'coef':model.params[name],'IC95_inf':ci.loc[name,0],'IC95_sup':ci.loc[name,1],'p':model.pvalues[name],'p_HC3':rob.pvalues[j],'IC95_HC3_inf':robustci[j,0],'IC95_HC3_sup':robustci[j,1]})
        x=model.model.exog; infl=model.get_influence(); cooks=infl.cooks_distance[0]
        bp=het_breuschpagan(model.resid,x); reset=linear_reset(model,power=2,use_f=True,cov_type='HC3')
        from scipy.stats import jarque_bera
        jb=jarque_bera(model.resid)
        for j,name in enumerate(model.model.exog_names):
            if name!='const':vif.append({'variable':target,'predictor':name,'VIF':variance_inflation_factor(x,j)})
        miss=df[target].isna(); raw=np.asarray(model.predict(design(df.loc[miss],cols))); clipped=np.clip(raw,*BOUNDS[target]); imputed.loc[miss,target]=clipped
        diag.append({'variable':target,'n_ajuste':int(model.nobs),'R2':model.rsquared,'R2_ajustado':model.rsquared_adj,'BP_p':bp[1],'RESET_HC3_p':float(reset.pvalue),'Jarque_Bera_p':jb.pvalue,'Cook_max':float(cooks.max()),'Cook_mayor_4_n':int((cooks>4/model.nobs).sum()),'faltantes_train':int(train[target].isna().sum()),'faltantes_test':int(test[target].isna().sum()),'recortes_train':int(((raw!=clipped)&(split.loc[miss,'particion'].to_numpy()=='train')).sum()),'recortes_test':int(((raw!=clipped)&(split.loc[miss,'particion'].to_numpy()=='test')).sum())})
        for idx,val,r in zip(df.index[miss],clipped,raw):predicted.append({'row_id':idx,'variable':target,'particion':split.loc[idx,'particion'],'estimacion_OLS':r,'imputacion_acotada':val})
    assert imputed[MASK].notna().all().all()
    for target in MASK:
        mask=df[target].notna(); pd.testing.assert_series_equal(imputed.loc[mask,target],df.loc[mask,target])
        lo,hi=BOUNDS[target];assert imputed[target].between(lo,hi).all()
    # Respaldo: abrirlo solo después de ajustar y congelar todas las predicciones.
    backup=pd.read_csv(DATA/'valores_originales_mcar.csv'); assert len(backup)==2960
    error=[]
    for target in MASK:
        cols=PREDICTORS[target]; true=backup.loc[backup.variable==target].set_index('row_index').original_value.sort_index()
        assert set(true.index)==set(df.index[df[target].isna()]); model=fitted[target]
        cvp=cv_predictions[target].set_index('row_id'); med=float(train[target].median())
        for part,ids in [('train_OOF_ocultos',true.index.intersection(train_ids)),('test_ocultos',true.index.intersection(test_ids))]:
            if part.startswith('train'):
                pp=cvp.loc[ids,'regresion']; mm=cvp.loc[ids,'mediana']
            else:
                pp=imputed.loc[ids,target]; mm=np.full(len(ids),med)
            for method,p in [('regresion',pp),('mediana',mm)]:error.append({'variable':target,'evaluacion':part,'estrategia':method,**scores(true.loc[ids],p)})
        ids=test.index[test[target].notna()]
        for method,p in [('regresion',predict_one(model,test.loc[ids],target,cols)),('mediana',np.full(len(ids),med))]:error.append({'variable':target,'evaluacion':'test_observados','estrategia':method,**scores(test.loc[ids,target],p)})
    tables={name:pd.DataFrame(rows) for name,rows in [('imputacion_asociaciones',associations),('imputacion_coeficientes',coef),('imputacion_diagnosticos',diag),('imputacion_VIF',vif),('imputacion_CV',cvrows),('imputacion_errores',error),('imputacion_predicciones',predicted)]}
    return fitted,imputed,tables

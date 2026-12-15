"""Regresión logística formativa: especificación fijada por S1/S2, validación cruzada agrupada."""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor
from sklearn.metrics import (confusion_matrix,accuracy_score,precision_score,recall_score,f1_score,
    roc_auc_score,average_precision_score,brier_score_loss,precision_recall_curve)
from datos_modelamiento import fit_f2_preprocessor, transform_f2

def fit_logit(train):
    fitted=fit_f2_preprocessor(train)
    x=sm.add_constant(transform_f2(train,fitted),has_constant='add')
    model=sm.Logit(train.Revenue.astype(int),x).fit(disp=False,maxiter=100)
    assert model.mle_retvals['converged'] and np.isfinite(model.params).all()
    return fitted,x,model

def predict_logit(df,fitted,model):
    return np.asarray(model.predict(sm.add_constant(transform_f2(df,fitted),has_constant='add')))

def choose_threshold(df,split):
    # Regla fijada: máximo F1 OOF en train, empate: umbral mayor; test no interviene.
    train_ids=split.loc[split.particion=='train','row_id'].to_numpy()
    oof=pd.Series(np.nan,index=train_ids,dtype=float)
    for fold in range(5):
        fit_ids=split.loc[(split.particion=='train')&(split.fold_train!=fold),'row_id']
        val_ids=split.loc[split.fold_train==fold,'row_id']
        fitted,_,model=fit_logit(df.loc[fit_ids])
        oof.loc[val_ids]=predict_logit(df.loc[val_ids],fitted,model)
    assert oof.notna().all()
    y=df.loc[train_ids,'Revenue'].astype(int)
    prec,rec,thresholds=precision_recall_curve(y,oof.loc[train_ids]); f1=2*prec[:-1]*rec[:-1]/np.maximum(prec[:-1]+rec[:-1],1e-15)
    k=np.flatnonzero(np.isclose(f1,f1.max(),rtol=0,atol=1e-12))[-1]
    return float(thresholds[k]),float(f1[k]),oof

def evaluate(y,p,threshold):
    y=np.asarray(y,dtype=int); p=np.asarray(p,dtype=float); z=(p>=threshold).astype(int)
    tn,fp,fn,tp=confusion_matrix(y,z,labels=[0,1]).ravel()
    return {'n':len(y),'umbral':threshold,'TN':int(tn),'FP':int(fp),'FN':int(fn),'TP':int(tp),
            'accuracy':accuracy_score(y,z),'precision':precision_score(y,z,zero_division=0),'recall':recall_score(y,z,zero_division=0),'F1':f1_score(y,z,zero_division=0),
            'ROC_AUC':roc_auc_score(y,p),'PR_AUC_AP':average_precision_score(y,p),'Brier':brier_score_loss(y,p)}

def coefficients(train,split,x,model):
    ci=model.conf_int(); groups=split.loc[train.index,'grupo'].to_numpy()
    cluster=sm.Logit(train.Revenue.astype(int),x).fit(disp=False,maxiter=100,cov_type='cluster',cov_kwds={'groups':groups})
    ci2=cluster.conf_int()
    tab=pd.DataFrame({'termino':model.params.index,'coef':model.params.values,'OR':np.exp(model.params.values),'p':model.pvalues.values,'IC95_OR_inf':np.exp(ci[0].values),'IC95_OR_sup':np.exp(ci[1].values),'p_cluster':cluster.pvalues.values,'IC95_OR_cluster_inf':np.exp(ci2[0].values),'IC95_OR_cluster_sup':np.exp(ci2[1].values)})
    vif=pd.DataFrame({'termino':x.columns[1:],'VIF':[variance_inflation_factor(x.to_numpy(),j) for j in range(1,x.shape[1])]})
    return tab,vif

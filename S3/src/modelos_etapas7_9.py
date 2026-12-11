"""Etapas 7–9. Solo entrenamiento para decisiones; evaluación del test reservada a etapa 10.
Desarrollo asistido por IA; requiere revisión e interpretación personal del equipo.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import chi2, spearmanr, ks_2samp
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.outliers_influence import variance_inflation_factor
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
from datos_modelamiento import ROOT, OUT, MASK, load_data, load_split
from imputacion_lineal import PREDICTORS, fit_one, predict_one

OUT7=OUT/'etapas7_9'
STRATEGIES=['eliminacion','mediana','regresion']
BASE=['ProductRelated_Duration','BounceRates','VisitorType']
NUM=['ProductRelated_Duration','BounceRates','ProductRelated','ExitRates','Administrative','Administrative_Duration','Informational','Informational_Duration','SpecialDay']
CAT=['VisitorType','Month','Weekend']
POOL=BASE+[c for c in NUM+CAT if c not in BASE]
LOGCOL=[c for c in NUM if c not in ['BounceRates','ExitRates','SpecialDay']]
PAIRS=[('Informational','Informational_Duration'),('Administrative','Administrative_Duration'),('ProductRelated','ProductRelated_Duration'),('BounceRates','ExitRates'),('PageValues','ExitRates')]
# PageValues se conserva exclusivamente para auditoría retrospectiva de una correlación de S1, nunca entra al diseño.
REFS=[.9509578407923648,.9407254697608093,.881630530756003,.6029212814781917,-.308002321188076]

def prep_imputation(fit, val, strategy):
    fit=fit.copy(); val=val.copy()
    if strategy=='eliminacion':return fit.dropna(subset=MASK),val.dropna(subset=MASK)
    for target in MASK:
        if strategy=='mediana':
            v=float(fit[target].median()); fit[target]=fit[target].fillna(v);val[target]=val[target].fillna(v)
        elif strategy=='regresion':
            cols=PREDICTORS[target]; model=fit_one(fit,target,cols)
            for d in [fit,val]:
                miss=d[target].isna();d.loc[miss,target]=predict_one(model,d.loc[miss],target,cols) if miss.any() else []
        else:raise ValueError(strategy)
    return fit,val

def transform_pair(fit,val,winsor=True):
    # Ajustar exclusivamente con fit. P1/P99 en cantidades/duraciones; log1p de asimétricas; tasas sin recorte adicional.
    a=fit[NUM].astype(float).copy();b=val[NUM].astype(float).copy(); limits={}
    for col in LOGCOL:
        lo,hi=a[col].quantile([.01,.99]) if winsor else (0,np.inf)
        limits[col]=[float(lo),float(hi)] if winsor else None
        a[col]=np.log1p(a[col].clip(lo,hi));b[col]=np.log1p(b[col].clip(lo,hi))
    scaler=StandardScaler().fit(a)
    A=pd.DataFrame(scaler.transform(a),columns=NUM,index=fit.index);B=pd.DataFrame(scaler.transform(b),columns=NUM,index=val.index)
    groups={c:[c] for c in NUM}; categories={}
    for c in CAT:
        series=fit[[c]].astype(str); levels=sorted(series[c].unique()); ref='Returning_Visitor' if c=='VisitorType' else ('False' if c=='Weekend' else series[c].value_counts().sort_index().idxmax())
        enc=OneHotEncoder(drop=[ref],handle_unknown='ignore',sparse_output=False).fit(series)
        names=list(enc.get_feature_names_out([c]));groups[c]=names
        for x,d in [(A,fit),(B,val)]:x[names]=enc.transform(d[[c]].astype(str))
        categories[c]={'reference':ref,'levels':levels}
    return A,B,groups,{'winsor':limits,'media_transformada':dict(zip(NUM,map(float,scaler.mean_))),'escala':dict(zip(NUM,map(float,scaler.scale_))),'categorias':categories}

def cols_for(spec,groups):return [z for x in spec for z in groups[x]]
def design(x,spec,groups):return sm.add_constant(x[cols_for(spec,groups)],has_constant='add')
def logit(x,y,spec,groups):
    m=sm.GLM(y,design(x,spec,groups),family=sm.families.Binomial()).fit(maxiter=100,tol=1e-10)
    if not m.converged or not np.isfinite(m.params).all() or np.max(np.abs(m.params))>35:raise ValueError('Ajuste no regularizado inestable: '+str(spec))
    return m

def fit_stats(m):
    k=len(m.params);return {'n':int(m.nobs),'k':k,'logLik':float(m.llf),'AIC':float(-2*m.llf+2*k),'BIC':float(-2*m.llf+np.log(m.nobs)*k)}
def score(y,p):return {'n':len(y),'ROC_AUC':roc_auc_score(y,p),'AP':average_precision_score(y,p),'Brier':brier_score_loss(y,p)}
def ordered(spec):return [c for c in POOL if c in spec]

def select(x,y,g,method):
    cache={}; trace=[]
    def fit(s):
        key=tuple(ordered(s));
        if key not in cache:cache[key]=logit(x,y,list(key),g)
        return cache[key]
    def record(action,s,m,**kw):trace.append({'accion':action,'variables':';'.join(s),**fit_stats(m),**kw})
    if method=='S1_S2':
        spec=BASE.copy();m=fit(spec);record('fijo_S1_S2',spec,m);return spec,m,trace
    if method=='stepwise':
        # Bidireccional por prueba de razón de verosimilitudes de bloques; umbrales de entrada/salida 0.05/0.10.
        spec=[];m=fit(spec);record('inicio',spec,m)
        for _ in range(2*len(POOL)+2):
            moved=False; candidates=[]
            for v in POOL:
                if v in spec:continue
                s=ordered(spec+[v]); mm=fit(s); p=chi2.sf(max(0,2*(mm.llf-m.llf)),len(mm.params)-len(m.params));candidates.append((p,v,s,mm))
            if candidates:
                p,v,s,mm=min(candidates,key=lambda a:(a[0],a[1]));
                if p<.05:spec,m=s,mm;record('agregar '+v,s,m,p_LR=p);moved=True
            candidates=[]
            for v in spec:
                s=ordered([z for z in spec if z!=v]);mm=fit(s);p=chi2.sf(max(0,2*(m.llf-mm.llf)),len(m.params)-len(mm.params));candidates.append((p,v,s,mm))
            if candidates:
                p,v,s,mm=max(candidates,key=lambda a:(a[0],a[1]));
                if p>.10:spec,m=s,mm;record('retirar '+v,s,m,p_LR=p);moved=True
            if not moved:break
        else:raise RuntimeError('Stepwise no estabilizó')
        return spec,m,trace
    # Backward independiente para cada IC, sobre mismas filas y misma verosimilitud binomial.
    assert method in ['AIC','BIC'];spec=POOL.copy();m=fit(spec);record('inicio',spec,m)
    while spec:
        candidates=[]
        for v in spec:
            s=ordered([z for z in spec if z!=v]);mm=fit(s);candidates.append((fit_stats(mm)[method],v,s,mm))
        value,v,s,mm=min(candidates,key=lambda a:(a[0],a[1]));
        if value>=fit_stats(m)[method]-1e-8:break
        spec,m=s,mm;record('retirar '+v,s,m)
    return spec,m,trace

def compare_imputations(train,split_train):
    counts=[]; distr=[]; corr=[]; cv=[]; preds={}; complete=train[MASK].notna().all(axis=1)
    # Descriptiva entrenamiento únicamente; la correlación histórica S1 se cita, no se usa el test para elegir.
    for strategy in STRATEGIES:
        f,_=prep_imputation(train,train,strategy)
        counts.append({'estrategia':strategy,'n_train':len(f),'cobertura_train':len(f)/len(train),'compras_train':int(f.Revenue.sum()),'conversion_train':f.Revenue.mean(),'imputadas_train':0 if strategy=='eliminacion' else int(train[MASK].isna().sum().sum())})
        for col in MASK:
            ref=train[col].dropna(); z=f[col];distr.append({'estrategia':strategy,'variable':col,'n':len(z),'media':z.mean(),'mediana':z.median(),'sd':z.std(),'q01':z.quantile(.01),'q99':z.quantile(.99),'media_observada_train':ref.mean(),'sd_observada_train':ref.std(),'KS_descriptivo':ks_2samp(ref,z).statistic})
        for (x,y),hist in zip(PAIRS,REFS):
            ref=train[[x,y]].dropna();new=f[[x,y]].dropna();old=spearmanr(ref[x],ref[y]).statistic;now=spearmanr(new[x],new[y]).statistic
            corr.append({'estrategia':strategy,'x':x,'y':y,'rho_S1_historico':hist,'rho_observado_train':old,'rho_estrategia_train':now,'cambio_abs_train':abs(now-old),'n':len(new),'alcance':'retrospectivo_no_predictor' if 'PageValues' in [x,y] else 'predictor_admisible'})
        ps=[]
        for k in range(5):
            fit=train.loc[split_train.fold_train!=k];val=train.loc[split_train.fold_train==k];f,v=prep_imputation(fit,val,strategy);x,z,g,_=transform_pair(f,v);m=logit(x,f.Revenue.astype(int),BASE,g);p=m.predict(design(z,BASE,g));ps.append(pd.Series(p,index=v.index))
        p=pd.concat(ps).sort_index();preds[strategy]=p
        assert p.index.is_unique and np.isfinite(p).all()
        for scope,ids in [('disponible',p.index),('comun_completo',train.index[complete])]:cv.append({'estrategia':strategy,'alcance':scope,'cobertura_train':len(ids)/len(train),**score(train.loc[ids,'Revenue'],p.loc[ids])})
    cv=pd.DataFrame(cv);full=cv.query("alcance=='disponible' and estrategia!='eliminacion'").set_index('estrategia');
    # Regla fijada antes de ejecutar: preferir cobertura completa; si diferencia AP <=0.005, usar OLS por menor error OOF oculto previo.
    diff=full.loc['regresion','AP']-full.loc['mediana','AP'];chosen='regresion' if diff>=-.005 else 'mediana'
    decision={'estrategia':chosen,'criterio':'Cobertura completa prioritaria; AP OOF train; tolerancia 0.005 en AP a favor de OLS por menor RMSE oculto OOF en etapa 6. Eliminación como referencia sobre casos comunes.','diferencia_AP_OLS_menos_mediana':float(diff),'no_test':True,'advertencia':'AP sobre OOF de procedimientos en train es descriptiva; elección del mejor puede ser optimista.'}
    return chosen,decision,{'comparacion_cobertura':pd.DataFrame(counts),'comparacion_distribuciones':pd.DataFrame(distr),'comparacion_correlaciones':pd.DataFrame(corr),'comparacion_imputacion_OOF':cv}

def fit_models(train,split_train,strategy):
    methods=['S1_S2','stepwise','AIC','BIC']; trace=[]; cv=[]; fold_specs=[]; ps={m:[] for m in methods}
    for k in range(5):
        f,v=prep_imputation(train.loc[split_train.fold_train!=k],train.loc[split_train.fold_train==k],strategy);x,z,g,_=transform_pair(f,v)
        for method in methods:
            spec,m,t=select(x,f.Revenue.astype(int),g,method);p=m.predict(design(z,spec,g));ps[method].append(pd.Series(p,index=v.index));fold_specs.append({'metodo':method,'fold':k,'variables':';'.join(spec),'n_train':len(f),'n_val':len(v),**score(v.Revenue,p)})
    f,_=prep_imputation(train,train,strategy);x,_,g,pre=transform_pair(f,f);fits={};coefs=[];summ=[];oof={};
    for method in methods:
        spec,m,t=select(x,f.Revenue.astype(int),g,method);fits[method]=(spec,m);trace.extend({'metodo':method,'paso':i,**row} for i,row in enumerate(t));p=pd.concat(ps[method]).sort_index();assert p.index.equals(train.index);oof[method]=p
        cv.append({'metodo':method,**score(train.Revenue,p)})
        summ.append({'metodo':method,'variables':';'.join(spec),'n_variables':len(spec),**fit_stats(m)})
        ci=m.conf_int();cluster=sm.GLM(f.Revenue.astype(int),design(x,spec,g),family=sm.families.Binomial()).fit(cov_type='cluster',cov_kwds={'groups':split_train.loc[f.index,'grupo'].to_numpy()});ci_cl=cluster.conf_int()
        for term,b in m.params.items():coefs.append({'metodo':method,'termino':term,'coef':b,'OR':np.exp(b),'IC95_inf':ci.loc[term,0],'IC95_sup':ci.loc[term,1],'OR_IC95_inf':np.exp(ci.loc[term,0]),'OR_IC95_sup':np.exp(ci.loc[term,1]),'p_clasico':m.pvalues[term],'IC95_cluster_inf':ci_cl.loc[term,0],'IC95_cluster_sup':ci_cl.loc[term,1],'p_cluster':cluster.pvalues[term]})
    cv=pd.DataFrame(cv);s=pd.DataFrame(summ);a=cv.set_index('metodo');# tercera familia: criterio parsimonioso BIC si AP queda dentro de 0.005 del AIC, en train.
    chosen_ic='BIC' if a.loc['BIC','AP']>=a.loc['AIC','AP']-.005 else 'AIC'
    decision={'modelo_3':chosen_ic,'criterio':'BIC si AP OOF train no es inferior al AIC en más de 0.005; ambos resultados conservados.','candidatos_principales':['S1_S2','stepwise',chosen_ic],'preprocesamiento':pre,'pool':POOL,'modelo_final':'pendiente_etapa10','test':'no consultado en etapas 7–9'}
    return f,x,g,fits,decision,{'modelos_resumen':s,'modelos_coeficientes':pd.DataFrame(coefs),'modelos_OOF':cv,'modelos_folds':pd.DataFrame(fold_specs),'modelos_seleccion_traza':pd.DataFrame(trace)}

def diagnostics(f,x,g,fits,split_train):
    vif=[];linear=[];summary=[];influential=[];sensitivity=[];category_counts=[];y=f.Revenue.astype(int)
    for method,(spec,m) in fits.items():
        X=design(x,spec,g);mat=X.to_numpy();rank=np.linalg.matrix_rank(mat);assert rank==mat.shape[1]
        for i,col in enumerate(X.columns):
            if col!='const':vif.append({'metodo':method,'termino':col,'VIF':variance_inflation_factor(mat,i)})
        checks=[]
        for col in [c for c in spec if c in NUM and x[c].nunique()>3]:
            # LR de dos términos polinómicos sobre escala transformada, no equivale a demostrar linealidad.
            aug=X.assign(**{col+'_cuadrado':x[col]**2,col+'_cubico':x[col]**3});diff=np.linalg.matrix_rank(aug)-rank
            if diff!=2:continue
            alt=sm.GLM(y,aug,family=sm.families.Binomial()).fit(maxiter=100)
            if not alt.converged:raise ValueError('Diagnóstico no convergió')
            lr=max(0,2*(alt.llf-m.llf));checks.append({'metodo':method,'variable':col,'LR':lr,'gl':2,'p':chi2.sf(lr,2)})
        if checks:
            adjusted=multipletests([r['p'] for r in checks],method='holm')[1];linear.extend({**r,'p_Holm':p,'alerta':bool(p<.05)} for r,p in zip(checks,adjusted))
        inf=m.get_influence(observed=True);cook=inf.cooks_distance[0];lev=inf.hat_matrix_diag;res=np.asarray(m.resid_deviance);pear=np.asarray(m.resid_pearson);n=len(f);k=len(m.params)
        summary.append({'metodo':method,'n':n,'k':k,'rango':rank,'condicion':np.linalg.cond(mat),'converge':m.converged,'deviance':m.deviance,'pearson_chi2':m.pearson_chi2,'resid_deviance_abs_gt2':int((abs(res)>2).sum()),'resid_pearson_abs_gt2':int((abs(pear)>2).sum()),'Cook_max':cook.max(),'Cook_gt_4_n':int((cook>4/n).sum()),'leverage_max':lev.max(),'leverage_gt_2k_n':int((lev>2*k/n).sum()),'prob_min':m.fittedvalues.min(),'prob_max':m.fittedvalues.max()})
        for i in np.argsort(-cook)[:10]:influential.append({'metodo':method,'row_id':f.index[i],'grupo':split_train.loc[f.index[i],'grupo'],'Cook':cook[i],'leverage':lev[i],'resid_deviance':res[i],'resid_pearson':pear[i],'Revenue':int(y.iloc[i]),'prob':m.fittedvalues.iloc[i]})
        # Sensibilidad (no exclusión automática): reajustar misma especificación sin 10 más influyentes, mismo escalado; no usar para seleccionar.
        keep=np.ones(n,dtype=bool);keep[np.argsort(-cook)[:10]]=False;alt=logit(x.loc[keep],y.loc[keep],spec,g)
        for col in [c for c in spec if c in CAT]:
            for level in sorted(f[col].astype(str).unique()):
                islevel=f[col].astype(str).eq(level).to_numpy(); yy=y.to_numpy(); n0=int(islevel.sum()); n1=int((islevel&keep).sum()); ev0=int(yy[islevel].sum()); ev1=int(yy[islevel&keep].sum());category_counts.append({'metodo':method,'variable':col,'nivel':level,'n':n0,'compras':ev0,'n_sin_10':n1,'compras_sin_10':ev1,'alerta_separacion':bool(ev1 in (0,n1))})
        for term,b in m.params.items():
            bb=alt.params[term];sensitivity.append({'metodo':method,'termino':term,'coef_original':b,'coef_sin_10_influyentes':bb,'delta':bb-b,'alerta_inestabilidad':bool(abs(bb)>15 or abs(bb-b)>1),'interpretacion':'posible separación; estimación no interpretable' if abs(bb)>15 else 'sensibilidad descriptiva'})
    return {'diagnostico_VIF':pd.DataFrame(vif),'diagnostico_logit':pd.DataFrame(linear),'diagnostico_residuos':pd.DataFrame(summary),'diagnostico_influyentes':pd.DataFrame(influential),'diagnostico_sensibilidad':pd.DataFrame(sensitivity),'diagnostico_categorias':pd.DataFrame(category_counts)}

def run(write=True):
    df=load_data();split,_=load_split(df);st=split.loc[split.particion=='train'].copy();train=df.loc[st.row_id].copy();assert train.index.equals(st.index) and len(train)==8631 and int(train.Revenue.sum())==1336
    strategy,d1,t1=compare_imputations(train,st)
    f,x,g,fits,d2,t2=fit_models(train,st,strategy)
    t3=diagnostics(f,x,g,fits,st);tables={**t1,**t2,**t3};decision={'imputacion':d1,'modelos':d2,'alcance':'Entrenamiento y folds agrupados exclusivamente; resultados de test, bootstrap y modelo final reservados a actividades posteriores.'}
    if write:
        OUT7.mkdir(exist_ok=True,parents=True)
        for n,t in tables.items():t.to_csv(OUT7/(n+'.csv'),index=False,lineterminator='\n')
        (OUT7/'decisiones.json').write_text(json.dumps(decision,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return tables,decision

if __name__=='__main__':
    tables,decision=run();print(json.dumps(decision['imputacion'],ensure_ascii=False,indent=2));print(decision['modelos']['modelo_3']);print(tables['comparacion_imputacion_OOF'].to_string(index=False));print(tables['modelos_resumen'].to_string(index=False));print(tables['modelos_OOF'].to_string(index=False));print(tables['diagnostico_residuos'].to_string(index=False));print(tables['diagnostico_logit'].query('alerta').to_string(index=False))

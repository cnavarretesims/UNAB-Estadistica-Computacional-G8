"""S3 etapas 10–12; asistencia IA declarada. No seleccionar con test."""
import json,time,argparse
import numpy as np,pandas as pd,statsmodels.api as sm
from scipy.special import expit
from scipy.stats import chi2
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss,precision_recall_curve,roc_curve
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.outliers_influence import variance_inflation_factor
import modelos_etapas7_9 as old
from datos_modelamiento import ROOT,OUT,MASK,load_data,load_split,sha
from imputacion_lineal import PREDICTORS,BOUNDS
DEST=OUT/'etapas10_12'; METHODS=['S1_S2','stepwise','AIC','BIC']; B=10000; SEED=20261211; TOL=.005
POOL=[c for c in old.POOL if c not in ['ProductRelated','Administrative','Informational_Duration']]
CURVES=['ProductRelated_Duration','BounceRates','ExitRates']
QUARTER=dict(zip(['Jan','Feb','Mar','Apr','May','June','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],['Q1']*3+['Q2']*4+['Q3']*3+['Q4']*3))
def calendar(f):
    d=f.copy();d['Month']=d.Month.map(QUARTER);assert d.Month.notna().all();return d

def prefit(f):
    a,_,g,meta=old.transform_pair(calendar(f),calendar(f));basis={}
    for c in CURVES:
        z=a[c].to_numpy();vals=z if c==CURVES[0] else z[f[c].to_numpy()>0];knots=np.unique(np.quantile(vals,[.2,.5,.8]));knots=knots[(knots>z.min()+1e-8)&(knots<z.max()-1e-8)]
        X=np.c_[np.ones(len(z)),z];info=[]
        for j,k in enumerate(knots):
            h=np.maximum(z-k,0);beta=np.linalg.lstsq(X,h,rcond=None)[0];r=h-X@beta;sd=r.std()
            if sd<1e-8:continue
            term=c+'_tramo'+str(j+1);u=r/sd;X=np.c_[X,u];g[c].append(term);info.append(dict(termino=term,nudo=float(k),beta=beta.tolist(),sd=float(sd)))
        basis[c]=info
    meta.update(basis=basis,groups=g);return meta

def basis_apply(z,info):
    X=np.c_[np.ones(len(z)),z];out={}
    for r in info:
        u=(np.maximum(z-r['nudo'],0)-X@np.array(r['beta']))/r['sd'];out[r['termino']]=u;X=np.c_[X,u]
    return out

def numeric(z,c,meta):
    z=np.asarray(z,float)
    if c in old.LOGCOL:z=np.log1p(np.clip(z,*meta['winsor'][c]))
    return (z-meta['media_transformada'][c])/meta['escala'][c]

def transform(f,meta):
    d=calendar(f);a=pd.DataFrame(index=f.index)
    for c in old.NUM:a[c]=numeric(d[c],c,meta)
    for c in old.CAT:
        cfg=meta['categorias'][c];s=d[c].astype(str);assert s.isin(cfg['levels']).all()
        for v in cfg['levels']:
            if v!=cfg['reference']:a[c+'_'+v]=s.eq(v).astype(float)
    for c,info in meta['basis'].items():
        for term,u in basis_apply(a[c].to_numpy(),info).items():a[term]=u
    return a

def design(f,meta,spec):return old.design(transform(f,meta),spec,meta['groups'])
def fit(f,meta,spec):
    X=design(f,meta,spec);m=sm.GLM(f.Revenue.astype(int),X,family=sm.families.Binomial()).fit(maxiter=100,tol=1e-10);assert m.converged and np.abs(m.params).max()<35;return m,X

def threshold(y,p):
    pr,re,t=precision_recall_curve(y,p);d=pr[:-1]+re[:-1];f=np.divide(2*pr[:-1]*re[:-1],d,out=np.zeros_like(d),where=d>0);j=np.flatnonzero(f>=f.max()-1e-12)[-1];return float(t[j]),float(f[j])
def metrics(y,p,t):
    y=np.asarray(y,int);p=np.asarray(p,float);z=p>=t;tn=int(((y==0)&~z).sum());fp=int(((y==0)&z).sum());fn=int(((y==1)&~z).sum());tp=int(((y==1)&z).sum());n=len(y)
    return dict(n=n,compras=int(y.sum()),umbral=t,TN=tn,FP=fp,FN=fn,TP=tp,accuracy=(tn+tp)/n,precision=tp/max(tp+fp,1),recall=tp/max(tp+fn,1),F1=2*tp/max(2*tp+fp+fn,1),ROC_AUC=roc_auc_score(y,p),AP=average_precision_score(y,p),Brier=brier_score_loss(y,p))
def coeff(m,f,X,st):
    ci=m.conf_int();cl=sm.GLM(f.Revenue.astype(int),X,family=sm.families.Binomial()).fit(cov_type='cluster',cov_kwds={'groups':st.loc[f.index,'grupo'].to_numpy()});cc=cl.conf_int()
    return [dict(termino=t,coef=b,OR=np.exp(b),IC95_inf=ci.loc[t,0],IC95_sup=ci.loc[t,1],OR_IC95_inf=np.exp(ci.loc[t,0]),OR_IC95_sup=np.exp(ci.loc[t,1]),IC95_cluster_inf=cc.loc[t,0],IC95_cluster_sup=cc.loc[t,1],p_clasico=m.pvalues[t],p_cluster=cl.pvalues[t]) for t,b in m.params.items()]

def diagnostics(f,spec,m,X):
    y=f.Revenue.astype(int);a=X.to_numpy();n,k=a.shape;rank=np.linalg.matrix_rank(a);assert rank==k
    vs=[dict(termino=t,VIF=float(variance_inflation_factor(a,j))) for j,t in enumerate(X.columns) if t!='const'];checks=[]
    for c in [v for v in spec if v in old.NUM and X[v].nunique()>4]:
        z=X[c];aug=X.assign(extra2=z**2,extra3=z**3);df=np.linalg.matrix_rank(aug)-rank
        if df<1:continue
        alt=sm.GLM(y,aug,family=sm.families.Binomial()).fit(maxiter=100);assert alt.converged;lr=max(0,2*(alt.llf-m.llf));checks.append(dict(variable=c,LR=lr,gl=df,p=chi2.sf(lr,df)))
    if checks:
        for r,p in zip(checks,multipletests([r['p'] for r in checks],method='holm')[1]):r.update(p_Holm=p,alerta=bool(p<.05))
    inf=m.get_influence(observed=True);cook=inf.cooks_distance[0];lev=inf.hat_matrix_diag;top=np.argsort(-cook)[:10];keep=np.ones(n,bool);keep[top]=False
    alt=sm.GLM(y.iloc[keep],X.iloc[keep],family=sm.families.Binomial()).fit(maxiter=100);delta=alt.params-m.params;cats=[]
    for c in [v for v in spec if v in old.CAT]:
        s=calendar(f)[c].astype(str).to_numpy();yy=y.to_numpy()
        for v in sorted(set(s)):
            z=s==v;nn=int((z&keep).sum());ev=int(yy[z&keep].sum());cats.append(dict(variable=c,nivel=v,n=int(z.sum()),compras=int(yy[z].sum()),n_sin10=nn,compras_sin10=ev,separacion=ev in [0,nn]))
    summ=dict(n=n,k=k,rango=rank,converge=m.converged,VIF_max=max(v['VIF'] for v in vs),Cook_max=cook.max(),Cook_gt_4_n=int((cook>4/n).sum()),leverage_gt_2k_n=int((lev>2*k/n).sum()),resid_deviance_abs_gt2=int((abs(m.resid_deviance)>2).sum()),resid_pearson_abs_gt2=int((abs(m.resid_pearson)>2).sum()),max_delta_sin10=float(abs(delta).max()),alertas_linealidad=sum(r['alerta'] for r in checks),separacion_sin10=any(r['separacion'] for r in cats) or not alt.converged or abs(alt.params).max()>15)
    return summ,vs,checks,cats

def select_models(train,st):
    old.POOL=POOL.copy();preds={m:[] for m in METHODS};foldrows=[];trace=[]
    for k in range(5):
        f,v=old.prep_imputation(train.loc[st.fold_train!=k],train.loc[st.fold_train==k],'regresion');meta=prefit(f);a=transform(f,meta);b=transform(v,meta);g=meta['groups']
        for method in METHODS:
            spec,m,t=old.select(a,f.Revenue.astype(int),g,method);p=m.predict(old.design(b,spec,g));preds[method].append(pd.Series(p,index=v.index));foldrows.append(dict(metodo=method,fold=k,variables=';'.join(spec),k=len(m.params),**old.score(v.Revenue,p)))
        print('Selección train fold',k,flush=True)
    f,_=old.prep_imputation(train,train,'regresion');meta=prefit(f);a=transform(f,meta);g=meta['groups'];fits={};summary=[];coefs=[];diag=[];vs=[];linear=[];cats=[]
    for method in METHODS:
        spec,m,t=old.select(a,f.Revenue.astype(int),g,method);X=old.design(a,spec,g);fits[method]=(spec,m,X);trace.extend(dict(metodo=method,paso=i,**r) for i,r in enumerate(t));p=pd.concat(preds[method]).sort_index();assert p.index.equals(train.index);thr,ff=threshold(train.Revenue,p)
        d,v,l,c=diagnostics(f,spec,m,X);diag.append(dict(metodo=method,**d));vs.extend(dict(metodo=method,**r) for r in v);linear.extend(dict(metodo=method,**r) for r in l);cats.extend(dict(metodo=method,**r) for r in c);coefs.extend(dict(metodo=method,**r) for r in coeff(m,f,X,st))
        summary.append(dict(metodo=method,variables=';'.join(spec),variables_n=len(spec),**old.fit_stats(m),ROC_AUC_OOF=roc_auc_score(train.Revenue,p),AP_OOF=average_precision_score(train.Revenue,p),Brier_OOF=brier_score_loss(train.Revenue,p),umbral_F1_OOF=thr,F1_OOF=ff,VIF_max=d['VIF_max'],alertas_linealidad=d['alertas_linealidad'],separacion_sin10=d['separacion_sin10']))
    s=pd.DataFrame(summary);a=s.set_index('metodo');ic='BIC' if a.loc['BIC','AP_OOF']>=a.loc['AIC','AP_OOF']-TOL else 'AIC';main=['S1_S2','stepwise',ic];valid=s[s.metodo.isin(main)&~s.separacion_sin10&(s.VIF_max<10)];assert len(valid),'Ningún candidato supera cribado'
    winner=valid[valid.AP_OOF>=valid.AP_OOF.max()-TOL].sort_values(['k','AP_OOF','metodo'],ascending=[True,False,True]).iloc[0].metodo
    dec=dict(modelo_final=winner,representante_IC=ic,candidatos=main,especificacion=fits[winner][0],umbral_F1_OOF=float(a.loc[winner,'umbral_F1_OOF']),test_usado_para_seleccion=False,criterio='Sin separación al retirar 10 influyentes; VIF <10; AP OOF a <=0.005 de la máxima y menor k. BIC si AP a <=0.005 de AIC. Curvatura residual se reporta; criterio exploratorio.',preprocesamiento=meta)
    tables={n:pd.DataFrame(v) for n,v in [('modelos_revisados',summary),('modelos_folds',foldrows),('traza_seleccion',trace),('coeficientes',coefs),('diagnostico_resumen',diag),('diagnostico_VIF',vs),('diagnostico_linealidad',linear),('diagnostico_categorias',cats)]};return f,meta,fits,dec,tables

def evaluate(train,test,f,meta,fits,tables):
    _,v=old.prep_imputation(train,test,'regresion');rows=[];roc=[];cal=[];a=tables['modelos_revisados'].set_index('metodo')
    for method,(spec,m,X) in fits.items():
        for part,d in [('train',f),('test',v)]:
            y=d.Revenue.astype(int);p=m.predict(design(d,meta,spec));thr=a.loc[method,'umbral_F1_OOF']
            for label,t in [('plantilla_0_5',.5),('F1_OOF_train',thr)]:rows.append(dict(metodo=method,particion=part,criterio=label,**metrics(y,p,t)))
            fp,tp,_=roc_curve(y,p);roc.extend(dict(metodo=method,particion=part,FPR=x,TPR=z) for x,z in zip(fp,tp))
            if part=='test':
                z=pd.DataFrame({'y':y,'p':p});z['bin']=pd.qcut(z.p,10,duplicates='drop');cal.extend(dict(metodo=method,bin=j,**r.to_dict()) for j,(_,r) in enumerate(z.groupby('bin',observed=True).agg(n=('y','size'),prob_media=('p','mean'),observada=('y','mean')).iterrows()))
    return dict(desempeno=pd.DataFrame(rows),curvas_ROC=pd.DataFrame(roc),calibracion=pd.DataFrame(cal))

def impact(train,test,st,meta,spec):
    rows=[];co=[];cv=[];common=test.index[test[MASK].notna().all(axis=1)];ct=train.index[train[MASK].notna().all(axis=1)]
    for strategy in old.STRATEGIES:
        pp=[]
        for k in range(5):
            a=train.loc[st.fold_train!=k];b=train.loc[st.fold_train==k];of,_=old.prep_imputation(a,a,'regresion');mp=prefit(of);f,v=old.prep_imputation(a,b,strategy);m,_=fit(f,mp,spec);pp.append(pd.Series(m.predict(design(v,mp,spec)),index=v.index))
        p=pd.concat(pp).sort_index();thr,ff=threshold(train.loc[p.index,'Revenue'],p);cv.append(dict(estrategia=strategy,alcance='disponible',**metrics(train.loc[p.index,'Revenue'],p,thr)));cv.append(dict(estrategia=strategy,alcance='comun_completo',**metrics(train.loc[ct,'Revenue'],p.loc[ct],thr)))
        f,v=old.prep_imputation(train,test,strategy);m,X=fit(f,meta,spec);co.extend(dict(estrategia=strategy,**r) for r in coeff(m,f,X,st));p=pd.Series(m.predict(design(v,meta,spec)),index=v.index)
        for scope,ids in [('disponible',v.index),('comun_completo',common)]:
            for label,t in [('plantilla_0_5',.5),('F1_OOF_train',thr)]:rows.append(dict(estrategia=strategy,alcance=scope,criterio=label,n_train=len(f),cobertura_test=len(ids)/len(test),cobertura_operativa=len(v)/len(test),**metrics(test.loc[ids,'Revenue'],p.loc[ids],t)))
    return dict(impacto_imputacion=pd.DataFrame(rows),impacto_coeficientes=pd.DataFrame(co),impacto_OOF=pd.DataFrame(cv))

def weighted_fit(X,y,w,start):
    beta=start.copy()
    for i in range(60):
        eta=X@beta;p=expit(eta);var=np.maximum(p*(1-p),1e-14);g=X.T@(w*(y-p));H=X.T@(X*(w*var)[:,None]);delta=np.linalg.solve(H,g);ll=np.dot(w,y*eta-np.logaddexp(0,eta));step=1.
        for j in range(12):
            cand=beta+step*delta;e=X@cand;new=np.dot(w,y*e-np.logaddexp(0,e))
            if new>=ll-1e-9:break
            step*=.5
        if new<ll-1e-9 or not np.isfinite(cand).all() or abs(cand).max()>35:raise ValueError('inestabilidad o separación')
        beta=cand
        if abs(step*delta).max()<1e-8 and abs(X.T@(w*(y-expit(X@beta)))).max()<1e-5:return beta
    raise ValueError('no converge')

def bootstrap(train,st,meta,spec,m,X,B=B):
    inv=pd.factorize(st.grupo,sort=True)[0];ng=len(np.unique(inv));n=len(train);base=X.to_numpy(float);y=train.Revenue.astype(int).to_numpy();start=m.params.to_numpy();names=list(X.columns);affected=[]
    for target,cols in PREDICTORS.items():
        if target not in spec:continue
        miss=train[target].isna().to_numpy();raw=train[target].to_numpy(float);Z=np.c_[np.ones(n),train[cols].to_numpy(float)];obs=~miss;affected.append((target,miss,Z[obs],raw[obs],Z[miss],obs))
    def build(w):
        xx=base.copy()
        for target,miss,A,b,M,obs in affected:
            ww=w[obs];beta=np.linalg.solve(A.T@(A*ww[:,None]),A.T@(ww*b));z=numeric(np.clip(M@beta,*BOUNDS[target]),target,meta);xx[miss,names.index(target)]=z
            for t,u in basis_apply(z,meta['basis'][target]).items():xx[miss,names.index(t)]=u
        return xx
    ones=np.ones(n);np.testing.assert_allclose(build(ones),base,rtol=1e-7,atol=1e-8);np.testing.assert_allclose(weighted_fit(base,y,ones,start),start,rtol=1e-6,atol=1e-7)
    rng=np.random.default_rng(SEED);dist=[];fail={};attempt=0;t0=time.monotonic()
    while len(dist)<B and attempt<B+max(100,int(.1*B)):
        attempt+=1;count=np.bincount(rng.integers(0,ng,size=ng),minlength=ng);w=count[inv].astype(float)
        try:dist.append(weighted_fit(build(w),y,w,start))
        except (ValueError,np.linalg.LinAlgError) as e:fail[str(e)]=fail.get(str(e),0)+1
        if attempt%1000==0:print('Bootstrap intentos',attempt,'válidas',len(dist),'s',round(time.monotonic()-t0,1),flush=True)
    assert len(dist)==B,(attempt,fail);dist=np.asarray(dist);ci=m.conf_int().to_numpy();bc=np.quantile(dist,[.025,.975],axis=0).T;rows=[]
    for j,name in enumerate(names):
        lo,hi=bc[j];c,d=ci[j];classic=(c>0 or d<0);boot=(lo>0 or hi<0);change=float(np.mean(np.sign(dist[:,j])!=np.sign(start[j])));ratio=(hi-lo)/(d-c)
        rows.append(dict(termino=name,coef=start[j],OR=np.exp(start[j]),IC95_clasico_inf=c,IC95_clasico_sup=d,IC95_boot_inf=lo,IC95_boot_sup=hi,OR_clasico_inf=np.exp(c),OR_clasico_sup=np.exp(d),OR_boot_inf=np.exp(lo),OR_boot_sup=np.exp(hi),SE_boot=dist[:,j].std(ddof=1),razon_ancho=ratio,cambio_signo=change,clasico_excluye_0=classic,boot_excluye_0=boot,alerta_estabilidad=bool(classic!=boot or ratio>1.5 or change>.10)))
    conv=[]
    for k in sorted(set(min(B,i) for i in [100,500,1000,2500,5000,10000])):conv.append(dict(B=k,max_delta_IC_vs_final=float(abs(np.quantile(dist[:k],[.025,.975],axis=0)-bc.T).max()),max_MCSE_media=float((dist[:k].std(axis=0,ddof=1)/np.sqrt(k)).max())))
    info=dict(B_validas=B,intentos=attempt,fallos=fail,n_grupos_train=ng,seed=SEED,metodo='Bootstrap de grupos train; reestimar OLS ponderada y Logit, mantener especificación, escala, nudos, recortes y categorías fijos. IC percentil condicional; no incluye incertidumbre de selección.',criterios='Discrepancia exclusión cero, razón de anchos >1.5 o cambios signo >10%; exploratorios.')
    return dict(bootstrap_coeficientes=pd.DataFrame(rows),bootstrap_convergencia=pd.DataFrame(conv)),dist,info

def contrasts(f,meta,spec,m,X,dist):
    # Efecto conjunto de cada función por tramos: OR Q75/Q25, con demás predictores constantes.
    rows=[]
    for c in CURVES:
        if c not in spec:continue
        lo,hi=f[c].quantile([.25,.75]);z=numeric([lo,hi],c,meta);d=np.zeros(len(X.columns));d[X.columns.get_loc(c)]=z[1]-z[0]
        for t,u in basis_apply(z,meta['basis'][c]).items():d[X.columns.get_loc(t)]=u[1]-u[0]
        beta=float(d@m.params);se=float(np.sqrt(d@m.cov_params()@d));q=np.quantile(dist@d,[.025,.975]);rows.append(dict(variable=c,valor_Q25=lo,valor_Q75=hi,log_OR=beta,OR=np.exp(beta),OR_IC95_clasico_inf=np.exp(beta-1.959963984540054*se),OR_IC95_clasico_sup=np.exp(beta+1.959963984540054*se),OR_IC95_boot_inf=np.exp(q[0]),OR_IC95_boot_sup=np.exp(q[1])))
    return pd.DataFrame(rows)

def save(tables):
    DEST.mkdir(parents=True,exist_ok=True)
    for n,t in tables.items():
        if n=='curvas_ROC':t.to_csv(DEST/(n+'.csv.gz'),index=False,lineterminator='\n',compression={'method':'gzip','mtime':0})
        else:t.to_csv(DEST/(n+'.csv'),index=False,lineterminator='\n')

def run(B=B,write=True):
    df=load_data();split,_=load_split(df);assert sha(OUT/'particion_70_30.csv')=='ed13576b91b694119f9634d6f9b9676e4e7babecd6b30da2cdf24cba04cd83de';st=split[split.particion=='train'];train=df.loc[st.row_id];assert len(train)==8631 and train.Revenue.sum()==1336
    f,meta,fits,dec,tables=select_models(train,st)
    if write:save(tables);(DEST/'decision_congelada.json').write_text(json.dumps(dec,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(tables['modelos_revisados'].to_string(index=False),flush=True);print('Selección congelada',dec['modelo_final'],dec['especificacion'],flush=True)
    test=df.loc[split.loc[split.particion=='test','row_id']];assert len(test)==3699 and test.Revenue.sum()==572
    tables.update(evaluate(train,test,f,meta,fits,tables));spec,m,X=fits[dec['modelo_final']];tables.update(impact(train,test,st,meta,spec))
    if write:save(tables)
    print(tables['desempeno'].query("particion=='test'").to_string(index=False),flush=True);print(tables['impacto_imputacion'].to_string(index=False),flush=True)
    bt,dist,info=bootstrap(train,st,meta,spec,m,X,B);tables.update(bt);tables['contrastes_no_lineales']=contrasts(f,meta,spec,m,X,dist)
    if write:save(tables);np.savez_compressed(DEST/'bootstrap_distribuciones.npz',coef=dist,terminos=np.asarray(X.columns,dtype=str));(DEST/'bootstrap_manifest.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(info,flush=True);return tables,dec,dist,info
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--bootstrap',type=int,default=B);run(p.parse_args().bootstrap)

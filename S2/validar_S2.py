"""Auditoría local independiente de resultados S2. Ejecutar desde cualquier ruta."""
from pathlib import Path
from types import SimpleNamespace
import hashlib,json
import numpy as np,pandas as pd,nbformat
from scipy import stats
R=Path(__file__).resolve().parents[1]; O=R/'S2/resultados'; S=R/'S1'; D=S/'datos_preparados'
manifest=json.loads((S/'manifest_analitico_S1.json').read_text())
assert all(hashlib.sha256((S/p).read_bytes()).hexdigest()==h for p,h in manifest['archivos'].items())
if (S/'manifest_linea_base.json').exists():
 full=json.loads((S/'manifest_linea_base.json').read_text());assert all(hashlib.sha256((S/p).read_bytes()).hexdigest()==h for p,h in full['archivos'].items())
df=pd.read_csv(D/'online_shoppers_mcar.csv'); raw=pd.read_csv(S/'datos/online_shoppers_intention.csv')
assert raw.duplicated().sum()==125 and df.shape==(12330,18) and df.Revenue.sum()==1908 and df.isna().sum().sum()==2960
B=pd.read_csv(O/'bootstrap_parametros.csv'); X=np.load(O/'distribuciones_bootstrap.npz'); checks=[]
for _,r in B.iterrows():
 x=df[r.variable].dropna().to_numpy(float);dist=X[r.variable];assert len(dist)==r.B>=10000
 np.testing.assert_allclose(np.quantile(dist,[.025,.975]),[r.percentil_inf,r.percentil_sup],rtol=1e-10)
 # BCa recalculado por SciPy a partir de la distribución bootstrap ya generada y jackknife interno.
 result=stats.bootstrap((x,),np.mean,method='BCa',n_resamples=0,batch=128,bootstrap_result=SimpleNamespace(bootstrap_distribution=dist))
 np.testing.assert_allclose([result.confidence_interval.low,result.confidence_interval.high],[r.BCa_inf,r.BCa_sup],rtol=1e-10,atol=1e-10)
 checks.append('BCa SciPy '+r.variable+': OK')
P=pd.read_csv(O/'permutacion.csv'); X=np.load(O/'distribuciones_permutacion.npz')
for _,r in P.iterrows():
 dist=X[r.variable];assert len(dist)==r.B
 b=np.sum(dist>=r.estadistico_S1) if r.variable=='VisitorType' else np.sum(abs(dist)>=abs(r.estadistico_S1))
 np.testing.assert_allclose(r.p_permutacion,(b+1)/(len(dist)+1)); assert b==r.b_extremos
C=pd.read_csv(O/'correlaciones_bootstrap.csv'); X=np.load(O/'distribuciones_correlaciones.npz')
for _,r in C.iterrows():
 d=df[[r.x,r.y]].dropna();np.testing.assert_allclose(stats.spearmanr(d[r.x],d[r.y]).statistic,r.rho_S1)
 dist=X[r.x+'__'+r.y];assert len(dist)==r.B;np.testing.assert_allclose(np.quantile(dist,[.025,.975]),[r.IC_inf,r.IC_sup])
M=pd.read_csv(O/'monte_carlo.csv'); X=np.load(O/'distribuciones_MC.npz')
for (_,r),key in zip(M.iterrows(),['fixed','mixed']):
 dist=X[key];assert len(dist)==r.B;np.testing.assert_allclose([dist.mean(),dist.std(ddof=1),dist.std(ddof=1)/np.sqrt(len(dist))],[r.media_compras,r.SD_compras,r.MCSE_media]);assert abs(dist.mean()-r.media_teorica)<5*r.MCSE_media
assert pd.read_csv(O/'robustez_hipotesis.csv').rechaza_H0.all()
for p in [R/'S2/Sumativa2_Simulacion.ipynb',*sorted((R/'S2/tutoriales').glob('*.ipynb'))]:
 n=nbformat.read(p,4);nbformat.validate(n);assert all(c.execution_count is not None and all(o.output_type!='error' for o in c.outputs) for c in n.cells if c.cell_type=='code'),p.name
 if p.name=='Sumativa2_Simulacion.ipynb':
  codes=[c for c in n.cells if c.cell_type=='code']; assert [c.execution_count for c in codes]==list(range(1,len(codes)+1));assert all(c.outputs for c in codes);assert len(codes)==8 and sum('image/png' in o.get('data',{}) for c in codes for o in c.outputs)==8
 checks.append(p.name+': todas las celdas de código ejecutadas sin errores')
for p,h in json.loads((O/'manifest_S2.json').read_text())['archivos'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
print('\n'.join(checks));print('Integridad S1, IC percentil y BCa, permutación, Spearman, MC, robustez, notebooks y huellas S2: OK.')

# Contraste independiente de requisitos críticos V2.
from scipy.stats import ttest_ind
from scipy.stats import skew,kurtosis
SHP=pd.read_csv(O/'forma_distribuciones.csv').set_index('variable')
assert len(SHP)==10
for col,row in SHP.iterrows():
 x=df[col].dropna().to_numpy(float);np.testing.assert_allclose([skew(x,bias=False),kurtosis(x,fisher=True,bias=False)],[row.asimetria,row.exceso_curtosis])
P=pd.read_csv(O/'permutacion.csv').set_index('variable'); X=np.load(O/'distribuciones_permutacion.npz')
for col in ['ProductRelated_Duration','BounceRates']:
 a=df.loc[df.Revenue,col].dropna().to_numpy();b=df.loc[~df.Revenue,col].dropna().to_numpy();test=ttest_ind(a,b,equal_var=False); ci=test.confidence_interval(.95); d=(a.mean()-b.mean())/np.sqrt(((len(a)-1)*a.var(ddof=1)+(len(b)-1)*b.var(ddof=1))/(len(a)+len(b)-2));rr=P.loc[col];np.testing.assert_allclose([a.mean()-b.mean(),ci.low,ci.high,d],[rr.diferencia_S1,rr.IC_diferencia_inf,rr.IC_diferencia_sup,rr.d_Cohen]); dist=X[col+'__diferencia'];assert len(dist)==20000;np.testing.assert_allclose((1+np.count_nonzero(np.abs(dist)>=abs(rr.diferencia_S1)))/(1+len(dist)),rr.p_perm_no_studentizado)
assert abs(P.loc['ProductRelated_Duration','diferencia_S1']-784.7813854801998)<1e-8
np.testing.assert_allclose(B.loc[B.variable=='Revenue','estimacion_S1'],1908/12330)
for col in df.columns:
 m=df[col].isna();
 if col in ['ProductRelated_Duration','BounceRates']: assert m.sum()==1480
 else: assert not m.any(),col
 # Comparar todas las observaciones no ocultas, no imputar.
 if pd.api.types.is_numeric_dtype(raw[col]): np.testing.assert_allclose(raw.loc[~m,col],df.loc[~m,col],rtol=1e-12,atol=1e-12)
 else: assert raw.loc[~m,col].equals(df.loc[~m,col]),col
policy=json.loads((O/'protocolo_S3.json').read_text()); assert policy['PageValues']['modelo_principal']=='excluir'
V=pd.read_csv(O/'resultados_validados_S3.csv'); assert len(V)==12 and V.tipo.value_counts().to_dict()=={'correlacion':5,'parametro':4,'contraste':3}
assert V.loc[V.id.str.contains('PageValues'),'recomendacion'].str.contains('Excluir PageValues').all()
assert V.loc[V.id=='BounceRates / ExitRates','estable'].eq(False).all()
assert V.loc[V.id=='Revenue','estable'].eq(True).all()
print('V2: asimetría/curtosis, Welch+IC+d, permutación en segundos, integridad MCAR, protocolo S3, 8 celdas con salidas y ocho gráficos: OK.')

# V5: comprobación independiente a partir de distribuciones y tasas observadas.
from math import ceil
profile=raw.groupby('VisitorType').Revenue.agg(['size','sum','mean'])
weights=profile['size']/len(raw); ps=profile['mean']; ns=profile['size']; N=len(raw)
M5=pd.read_csv(O/'monte_carlo_incertidumbre_V5.csv'); T5=pd.read_csv(O/'metas_comerciales_V5.csv'); C5=pd.read_csv(O/'convergencia_V5.csv')
X5=np.load(O/'distribuciones_MC_V5.npz'); U5=pd.read_csv(O/'umbrales_robustez_V5.csv')
assert len(M5)==6 and len(T5)==12 and len(C5)==24 and len(U5)==27
assert set(M5.cuota_nuevos_pp)=={-5,0,5} and set(T5.meta_pct)=={15.,16.}
for _,row in M5.iterrows():
 shift=int(row.cuota_nuevos_pp);kind=row.modelo;w=weights.copy();w.loc['New_Visitor']+=shift/100;w.loc['Returning_Visitor']-=shift/100
 q=float((w*ps).sum());vp=float((w*w*ps*(1-ps)/ns).sum()) if kind=='Tasas remuestreadas' else 0.
 de=np.sqrt(N*q*(1-q)+N*(N-1)*vp)
 values=X5[f'{shift:+d}_{"fijas" if kind=="Tasas fijas" else "remuestreadas"}']; assert len(values)==row.B==100000 and ((values>=0)&(values<=N)).all()
 np.testing.assert_allclose([row.media_teorica,row.DE_teorica],[N*q,de],rtol=1e-10)
 np.testing.assert_allclose([row.media,row.DE,row.MCSE_media,row.q025,row.q975],[values.mean(),values.std(ddof=1),values.std(ddof=1)/np.sqrt(len(values)),*np.quantile(values,[.025,.975])],rtol=1e-10)
 assert abs(values.mean()-N*q)<5*row.MCSE_media and abs(row.DE-de)/de<.02
 for _,t in T5[(T5.cuota_nuevos_pp==shift)&(T5.modelo==kind)].iterrows():
  target=ceil(N*t.meta_pct/100); prob=(values>=target).mean();assert target==t.meta_compras
  np.testing.assert_allclose([t.prob_cumplir,t.prob_no_cumplir,t.MCSE_prob],[prob,1-prob,np.sqrt(prob*(1-prob)/len(values))],rtol=1e-10,atol=1e-12)
 for _,c in C5[(C5.cuota_nuevos_pp==shift)&(C5.modelo==kind)].iterrows():
  v=values[:int(c.B)];prob=(v>=ceil(N*.16)).mean()
  np.testing.assert_allclose([c.media,c.MCSE_media,c.prob_meta_16,c.MCSE_prob],[v.mean(),v.std(ddof=1)/np.sqrt(len(v)),prob,np.sqrt(prob*(1-prob)/len(v))],rtol=1e-10,atol=1e-12)
R5=pd.read_csv(O/'robustez_parametros.csv');RC5=pd.read_csv(O/'robustez_correlaciones.csv');C=pd.read_csv(O/'correlaciones_bootstrap.csv')
for _,row in U5.iterrows():
 if row.tipo=='parametro':worst=R5.loc[(R5.variable==row.id)&(R5.escenario!='Oficial'),'delta_rel_pct'].abs().max();stable=worst<=row.umbral
 else:
  x,y=row.id.split(' / ');worst=RC5.loc[(RC5.x==x)&(RC5.y==y),'delta_rho'].abs().max();stable=bool(C.loc[(C.x==x)&(C.y==y),'estable'].iloc[0]) and worst<=row.umbral
 np.testing.assert_allclose(row.peor_cambio,worst,rtol=1e-10);assert bool(row.estable)==stable
assert U5.query("tipo=='parametro'").groupby('id').estable.nunique().eq(1).all()
print('V5: 6 escenarios-modelo, 12 probabilidades, 24 controles de convergencia y 27 diagnósticos de tolerancia comprobados.')

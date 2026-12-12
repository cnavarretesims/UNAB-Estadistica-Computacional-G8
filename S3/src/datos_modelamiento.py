"""Preparación compartida F2/S3. La línea base S1/S2 es de solo lectura."""
from pathlib import Path
import hashlib, json, itertools
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT/'S1/datos_preparados'
OUT = ROOT/'S3/resultados'
MASK = ['ProductRelated_Duration','BounceRates']
GROUP_COLS_EXCLUDED = set(MASK + ['Revenue','PageValues'])
SEED = 42
F2_NUM = MASK.copy()
F2_CAT = ['VisitorType']

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def load_data():
    manifest = read_json(ROOT/'S1/manifest_analitico_S1.json')
    p=DATA/'online_shoppers_mcar.csv'
    assert sha(p)==manifest['archivos']['datos_preparados/online_shoppers_mcar.csv']
    df=pd.read_csv(p)
    assert df.shape==(12330,18) and int(df.Revenue.sum())==1908
    assert df[MASK].isna().sum().tolist()==[1480,1480]
    assert df.drop(columns=MASK).notna().all().all()
    return df

def group_ids(df):
    # Firma conservadora: únicamente predictores completos admisibles, nunca y ni valores ocultos.
    cols=[c for c in df.columns if c not in GROUP_COLS_EXCLUDED]
    hashes=pd.util.hash_pandas_object(df[cols],index=False)
    # Validación de ausencia de colisiones en las firmas observadas.
    assert hashes.nunique()==len(df[cols].drop_duplicates())
    return pd.factorize(hashes,sort=True)[0],cols

def build_split(df):
    y=df.Revenue.astype(int).to_numpy(); groups,cols=group_ids(df)
    folds=np.full(len(df),-1,dtype=int)
    for i,(_,v) in enumerate(StratifiedGroupKFold(n_splits=10,shuffle=True,random_state=SEED).split(df,y,groups)):
        folds[v]=i
    assert (folds>=0).all()
    # Elegir tres folds de diez únicamente por tamaños y prevalencia, sin ajustar modelos.
    target_n=round(.30*len(df)); target_pos=round(.30*y.sum())
    candidates=[]
    for comb in itertools.combinations(range(10),3):
        test=np.isin(folds,comb)
        candidates.append((abs(test.sum()-target_n)+4*abs(y[test].sum()-target_pos),comb))
    chosen=min(candidates)[1]; test=np.isin(folds,chosen); train=np.flatnonzero(~test)
    cv=np.full(len(df),-1,dtype=int)
    for i,(_,v) in enumerate(StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=SEED).split(df.iloc[train],y[train],groups[train])):
        cv[train[v]]=i
    split=pd.DataFrame({'row_id':np.arange(len(df)),'particion':np.where(test,'test','train'),'grupo':groups,'fold_train':cv})
    assert split.groupby('grupo').particion.nunique().max()==1
    assert split.loc[~test].groupby('grupo').fold_train.nunique().max()==1
    assert (cv[~test]>=0).all() and (cv[test]==-1).all()
    summary={p:{'n':int((split.particion==p).sum()),'compras':int(y[split.particion==p].sum()),'grupos':int(split.loc[split.particion==p,'grupo'].nunique()),'completos':int(df.loc[split.particion==p,MASK].notna().all(axis=1).sum())} for p in ['train','test']}
    meta={'semilla':SEED,'metodo':'StratifiedGroupKFold 10; tres folds de prueba elegidos por tamaño y prevalencia; CV train 5 folds agrupados','folds_test':list(chosen),'columnas_firma':cols,'n_grupos':int(len(np.unique(groups))),'dataset_sha256':sha(DATA/'online_shoppers_mcar.csv'),'resumen':summary,'advertencia':'La exploración S1/S2 utilizó toda la base; F2 usa test compartido. No es prueba externa independiente. No ajustar ni elegir modelos por métricas test.'}
    return split,meta

def load_split(df):
    p=OUT/'particion_70_30.csv'; meta=read_json(OUT/'particion_manifest.json')
    assert sha(p)==meta['particion_sha256']
    actual=pd.read_csv(p); expected,meta2=build_split(df)
    pd.testing.assert_frame_equal(actual,expected)
    assert all(meta[k]==v for k,v in meta2.items())
    return actual,meta

def fit_f2_preprocessor(train):
    # Medianas en escala original, log1p de duración, escalado y categorías ajustadas en train.
    imputer=SimpleImputer(strategy='median').fit(train[F2_NUM])
    x=imputer.transform(train[F2_NUM]); x[:,0]=np.log1p(x[:,0])
    scaler=StandardScaler().fit(x)
    encoder=OneHotEncoder(drop=['Returning_Visitor'],handle_unknown='error',sparse_output=False).fit(train[F2_CAT])
    return imputer,scaler,encoder

def transform_f2(df, fitted):
    imputer,scaler,encoder=fitted
    x=imputer.transform(df[F2_NUM]); x[:,0]=np.log1p(x[:,0])
    return pd.DataFrame(np.column_stack([scaler.transform(x),encoder.transform(df[F2_CAT])]),index=df.index,columns=['log1p_duracion_z','rebote_z',*encoder.get_feature_names_out(F2_CAT)])

if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    df=load_data(); split,meta=build_split(df)
    p=OUT/'particion_70_30.csv'; split.to_csv(p,index=False,lineterminator='\n')
    meta['particion_sha256']=sha(p)
    (OUT/'particion_manifest.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(meta,ensure_ascii=False,indent=2))

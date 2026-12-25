from pathlib import Path
import urllib.request,hashlib,json
import pandas as pd,numpy as np,duckdb
# NumPy logistic regression by damped Newton steps.
class Logistic:
    def __init__(self,positive_weight):
        self.weight=positive_weight
    def transform(self,x):
        return np.column_stack([np.ones(len(x)),np.clip((x.to_numpy()-self.mean)/self.scale,-20,20)])
    def fit(self,x,y):
        self.mean=x.to_numpy().mean(0)
        self.scale=x.to_numpy().std(0)
        X=self.transform(x)
        y=y.to_numpy()
        w=np.where(y==1,self.weight,1.)
        b=np.zeros(X.shape[1])
        penalty=np.eye(len(b))
        penalty[0,0]=0
        for _ in range(60):
            prob=1/(1+np.exp(-np.clip(X@b,-40,40)))
            g=X.T@(w*(prob-y))+penalty@b
            H=X.T@((w*prob*(1-prob))[:,None]*X)+penalty
            step=np.linalg.solve(H,g)
            b-=step/max(1,np.max(np.abs(step)))
            if np.max(np.abs(step))<1e-7:break
        else: raise RuntimeError('convergence failed')
        self.b=b
    def rank_score(self,x):return self.transform(x)@self.b

def curve(y,s):
    t=pd.DataFrame(dict(y=np.asarray(y),s=np.asarray(s))).groupby('s').y.agg(['sum','size']).sort_index(ascending=False)
    tp=t['sum'].cumsum()
    fp=t['size'].cumsum()-tp
    ap=((tp/(tp+fp))*t['sum']).sum()/tp.iloc[-1]
    auc=np.trapezoid(np.r_[0,tp/tp.iloc[-1]],np.r_[0,fp/fp.iloc[-1]])
    return float(ap),float(auc)
def average_precision_score(y,s):return curve(y,s)[0]
def roc_auc_score(y,s):return curve(y,s)[1]
root=Path(__file__).resolve().parents[1]
out=root/'03_Results'
path=root/'02_Raw_Data/creditcard.csv'
path.parent.mkdir(exist_ok=True,parents=True)
if not path.exists():
    urllib.request.urlretrieve('https://storage.googleapis.com/download.tensorflow.org/data/creditcard.csv',path)
assert hashlib.sha256(path.read_bytes()).hexdigest()=='76274b691b16a6c49d3f159c883398e03ccd6d1ee12d9d8ee38f4b4b98551a89'
a=pd.read_csv(path)
assert len(a)==284807 and a.Class.sum()==492 and a.Class.isin([0,1]).all()
assert np.isfinite(a.values).all() and a.Amount.min()>=0 and a.Time.is_monotonic_increasing
dup=a.duplicated()
h=(a.Time//3600).astype(int)
train=h<24
valid=(h>=24)&(h<36)
test=h>=36
x=a.drop(columns=['Time','Class']).copy()
x.Amount=np.log1p(x.Amount)
y=a.Class
print('exact repeats',dup.sum(),flush=True)
models={'Logistic':Logistic(1),'Weighted logistic':Logistic(10)}
for model in models.values(): model.fit(x[train],y[train])
def score(mask,name):
    s=a.Amount[mask] if name=='Amount only' else models[name].rank_score(x[mask])
    return pd.DataFrame(dict(row_id=a.index[mask]+1,hour_id=h[mask],score=s,label=y[mask])).sort_values(['hour_id','score','row_id'],ascending=[True,False,True])
def evaluate(df,k):
    pick=df.groupby('hour_id').cumcount()<k
    tp=int(df.label[pick].sum())
    return dict(capacity=k,reviews=int(pick.sum()),found=tp,missed=int(df.label.sum()-tp),false_alerts=int(pick.sum()-tp),precision=tp/pick.sum(),recall=tp/df.label.sum())
v=[]
for name in [*models,'Amount only']:
    z=score(valid,name)
    v.append(dict(model=name,ap=average_precision_score(z.label,z.score),**evaluate(z,5)))
best=max(v,key=lambda r:(r['found'],r['ap']))['model']
pd.DataFrame(v).to_csv(out/'validation.csv',index=False)
z=score(test,best)
assert z.row_id.is_unique and z.hour_id.nunique()==12
db=duckdb.connect()
db.register('scores',z)
hourly=db.sql((root/'04_SQL/hourly.sql').read_text()).df().astype(int)
for k,t in evaluate(z,5).items():
    if k in hourly:assert hourly[k].sum()==t
hourly.to_csv(out/'hourly.csv',index=False)
cap=pd.DataFrame([evaluate(z,k) for k in [1,2,3,5,8,10,15,20]])
cap.to_csv(out/'capacity.csv',index=False)
splits=pd.DataFrame([dict(split=n,rows=int(m.sum()),frauds=int(y[m].sum()),exact_repeats=int(dup[m].sum())) for n,m in [('train',train),('validation',valid),('test',test)]])
splits.to_csv(out/'splits.csv',index=False)
summary=dict(model=best,average_precision=average_precision_score(z.label,z.score),roc_auc=roc_auc_score(z.label,z.score),test=evaluate(z,5),amount_baseline=evaluate(score(test,'Amount only'),5),test_unique_only=evaluate(z.loc[~dup.loc[z.index]],5))
(out/'metrics.json').write_text(json.dumps(summary,indent=2))
print(v,summary,splits)

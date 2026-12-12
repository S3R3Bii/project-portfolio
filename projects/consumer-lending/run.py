"""Leakage checks on fictional applications. No capstone scores are inferred."""
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score
from lightgbm import LGBMClassifier

rng = np.random.default_rng(81)
# Simulate repeated applicants to exercise group isolation.
applicant = np.repeat(np.arange(800),2)
x = rng.normal(size=(800,5))[applicant]+rng.normal(0,.25,(len(applicant),5))
y = rng.binomial(1,1/(1+np.exp(2.6-x[:,0]+.5*x[:,1])))
x[rng.random(x.shape)<.06] = np.nan
models = {
    "Logistic": LogisticRegression(),
    "Random forest": RandomForestClassifier(n_estimators=60,random_state=9),
    "Histogram boosting": HistGradientBoostingClassifier(random_state=9),
    "LightGBM (synthetic extension)": LGBMClassifier(n_jobs=1,verbosity=-1,random_state=9),
}
for name,model in models.items():
    oof = np.full(len(x),np.nan)
    for train,valid in StratifiedGroupKFold(5,shuffle=True,random_state=13).split(x,y,applicant):
        assert not set(applicant[train]).intersection(applicant[valid])
        assert np.isnan(oof[valid]).all()
        fit = make_pipeline(SimpleImputer(),StandardScaler(),model).fit(x[train],y[train])
        assert np.allclose(fit[0].statistics_,np.nanmean(x[train],axis=0))
        oof[valid] = fit.predict_proba(x[valid])[:,1]
    assert np.isfinite(oof).all()
    queue = np.argsort(-oof,kind='stable')[:len(y)//10]
    print('SYNTHETIC ONLY',name,'AUC',round(roc_auc_score(y,oof),3),
          'AP',round(average_precision_score(y,oof),3),
          'top-decile lift',round(y[queue].mean()/y.mean(),2))

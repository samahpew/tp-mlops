import yaml, numpy as np, pandas as pd, joblib
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer
from sklearn.linear_model import LogisticRegression

p = yaml.safe_load(open('params.yaml'))['defi']
tr = pd.read_csv('data/prepare/train.csv')
X, y = tr.drop(columns='fraude'), tr['fraude']
prep = ColumnTransformer([('log', FunctionTransformer(np.log10), ['montant'])],
                         remainder='passthrough')
m = make_pipeline(prep, LogisticRegression(C=p['C'], max_iter=1000)).fit(X, y)
joblib.dump(m, 'models/model.pkl')
print('entrainement defi : modele ecrit dans models/model.pkl')
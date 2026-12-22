import sys
import mlflow
from mlflow import MlflowClient

sys.stdout.reconfigure(encoding='utf-8')
mlflow.set_tracking_uri('http://127.0.0.1:5000')
nom = sys.argv[1]
c = MlflowClient()
v = max(int(m.version) for m in c.search_model_versions(f"name='{nom}'"))
c.set_registered_model_alias(nom, 'production', v)
print(nom, ': version', v, 'promue (alias production)')

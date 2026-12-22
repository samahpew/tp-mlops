import requests

r = requests.get('http://127.0.0.1:4200/api/deployments/name/'
                 'reentrainement-fraude/hebdomadaire', timeout=30)
r.raise_for_status()
print(r.json()['id'])

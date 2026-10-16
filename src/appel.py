import requests

URL = 'http://127.0.0.1:8000/invocations'

ok = {'dataframe_records': [{'montant': 8500.0, 'anciennete': 3,
                             'freq_24h': 9, 'nuit': 1}]}
r = requests.post(URL, json=ok)
print('REQUETE VALIDE   :', r.status_code, r.text)

ko = {'dataframe_records': [{'montant': 8500.0}]}
r = requests.post(URL, json=ko)
print('REQUETE INVALIDE :', r.status_code, r.text)
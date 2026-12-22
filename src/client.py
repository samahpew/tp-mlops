import sys, time, json, statistics, requests

sys.stdout.reconfigure(encoding='utf-8')
PORT = sys.argv[1] if len(sys.argv) > 1 else '8100'
URL = f'http://127.0.0.1:{PORT}/invocations'
CORPS = {'dataframe_records': [{'montant': 8500.0, 'anciennete': 3,
                                'freq_24h': 9, 'nuit': 1}]}

r = requests.post(URL, json=CORPS, timeout=30)
print('reponse :', r.status_code, r.json())

lat = []
for _ in range(50):
    t = time.perf_counter()
    requests.post(URL, json=CORPS, timeout=30)
    lat.append((time.perf_counter() - t) * 1000)
lat.sort()
mediane = round(statistics.median(lat), 1)
p95 = round(lat[int(0.95 * len(lat))], 1)
print('mediane', mediane, 'ms')
print('p95    ', p95, 'ms')
json.dump({'port': PORT, 'mediane_ms': mediane, 'p95_ms': p95},
          open(f'reports/client_{PORT}.json', 'w'))

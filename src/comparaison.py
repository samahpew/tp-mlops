import sys, os, json, pathlib, mlflow
from mlflow import MlflowClient

sys.stdout.reconfigure(encoding='utf-8')
mlflow.set_tracking_uri('http://127.0.0.1:5000')
c = MlflowClient()
exp = c.get_experiment_by_name('tp6-automl-deploiement')


def dernier_run(prefixe):
    runs = c.search_runs([exp.experiment_id],
                         order_by=['attributes.start_time DESC'])
    for r in runs:
        if r.info.run_name.startswith(prefixe) and 'f1' in r.data.metrics:
            return r.data.metrics['f1'], r.data.params.get('modele', '?')
    return None, '?'


def taille_dossier(d):
    return sum(f.stat().st_size for f in pathlib.Path(d).rglob('*') if f.is_file())


def dossier_modele_h2o():
    trouves = []
    for f in pathlib.Path('mlartifacts').rglob('MLmodel'):
        if 'h2o:' in f.read_text(encoding='utf-8', errors='ignore'):
            trouves.append(f)
    if not trouves:
        return None
    return max(trouves, key=lambda p: p.stat().st_mtime).parent


def lire(port):
    p = pathlib.Path(f'reports/client_{port}.json')
    return json.load(open(p)) if p.exists() else None


f1_h2o, mod_h2o = dernier_run('h2o')
f1_fl, mod_fl = dernier_run('flaml')
d = dossier_modele_h2o()
t_h2o = f'{taille_dossier(d) / 1e6:.1f} Mo' if d else '?'
t_fl = f"{os.path.getsize('models/model_flaml.pkl') / 1e3:.0f} Ko" \
    if os.path.exists('models/model_flaml.pkl') else '?'
t_man = f"{os.path.getsize('models/model.pkl') / 1e6:.1f} Mo" \
    if os.path.exists('models/model.pkl') else '?'
ch, cf = lire(8100), lire(8101)
lat_h = f"{ch['mediane_ms']} ms (p95 {ch['p95_ms']})" if ch else '?'
lat_f = f"{cf['mediane_ms']} ms (p95 {cf['p95_ms']})" if cf else '?'
fmt = lambda x: f'{x:.4f}' if x is not None else '?'

lignes = [
    '| Critere | Manuel (TP 3) | H2O AutoML | FLAML |',
    '|---|---|---|---|',
    f'| F1 sur le jeu test | 0.8669 | {fmt(f1_h2o)} | {fmt(f1_fl)} |',
    f'| Modele retenu | foret 300 | {mod_h2o[:26]} | {mod_fl} |',
    f'| Latence mediane | non mesuree | {lat_h} | {lat_f} |',
    f'| Taille du modele | {t_man} | {t_h2o} | {t_fl} |',
    '| Dependances en prod | Python | Python + Java + serveur H2O | Python |',
    '| Explicabilite | a completer | a completer | a completer |',
]
txt = '\n'.join(lignes) + '\n'
open('reports/tp6_comparaison.md', 'w', encoding='utf-8').write(txt)
print(txt)
print('-> ecrit dans reports/tp6_comparaison.md')

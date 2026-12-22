"""Journalise les TP 9, 10 et 11 dans MLflow (une experience par TP), comme les TP precedents.
Les valeurs sont celles mesurees pendant les seances (voir bilan-tp10.md et bilan-tp11.md).
Usage (serveur MLflow lance sur le port 5000, depuis tp-mlops) :
    python src/journaliser_tp9_11.py"""
import mlflow

mlflow.set_tracking_uri("http://127.0.0.1:5000")
BENALI = {"benali_montant": 1800, "benali_anciennete": 30, "benali_freq_24h": 4, "benali_nuit": 1}


def run(experience, nom, params, metriques, tags, artefacts=(), dossiers=()):
    mlflow.set_experiment(experience)
    with mlflow.start_run(run_name=nom):
        mlflow.log_params(params)
        mlflow.log_metrics(metriques)
        mlflow.set_tags(tags)
        for f in artefacts:
            mlflow.log_artifact(f)
        for d, cible in dossiers:
            mlflow.log_artifacts(d, artifact_path=cible)
    print(f"{experience} / {nom} : ok")


# ---------------- TP 9 : Docker et Kubernetes ----------------
run("tp9-docker-kubernetes", "fraude-api-1.0-docker",
    dict(BENALI, image="fraude-api:1.0", base="python:3.12-slim", sklearn="1.9.1",
         port="8000"),
    {"probabilite_benali": 0.8899, "taille_image_contenu_mo": 157, "taille_image_disque_mo": 691},
    {"tp": "9", "partie": "A - Docker"},
    artefacts=["fraude-api/Dockerfile", "fraude-api/requirements.txt", "fraude-api/api/main.py"])
run("tp9-docker-kubernetes", "fraude-api-kind-deploiement",
    {"cluster": "kind tp-mlops", "replicas": 2, "replicas_montee": 4,
     "readinessProbe": "/health", "preStop": "sleep 5",
     "cpu_request": "100m", "cpu_limit": "500m", "mem_request": "256Mi", "mem_limit": "512Mi"},
    {"probabilite_benali": 0.8899},
    {"tp": "9", "partie": "B - Kubernetes", "versions": "1.0 -> 2.0 -> 2.1 (panne) -> undo"},
    artefacts=["fraude-api/api/client.py"], dossiers=[("fraude-api/k8s", "k8s")])

# ---------------- TP 10 : API REST securisee ----------------
D10 = "tp10-api/"
run("tp10-api-rest-securite", "chargement-modele",
    {"clients": 1, "requetes": 200},
    {"rps_charge_une_fois": 12, "mediane_ms_charge_une_fois": 78.2, "p95_ms_charge_une_fois": 101.2,
     "rps_recharge": 3, "mediane_ms_recharge": 321.0, "p95_ms_recharge": 444.1,
     "rapport_mediane": 4.1},
    {"tp": "10", "etape": "6"}, artefacts=[D10 + "api/main.py", D10 + "api/main_lent.py"])
run("tp10-api-rest-securite", "workers-uvicorn",
    {"clients": 20, "requetes": 400},
    {"rps_1_worker": 10, "mediane_ms_1_worker": 1939.9, "p95_ms_1_worker": 2842.8,
     "rps_2_workers": 20, "mediane_ms_2_workers": 982.1, "p95_ms_2_workers": 1566.4},
    {"tp": "10", "etape": "7"})
run("tp10-api-rest-securite", "securite-brouillon-vs-securisee",
    dict(BENALI, limite_par_minute=60, longueur_cle=43, https="certificat local"),
    {"probabilite_benali": 0.8899, "tests_pytest_reussis": 5,
     "dictionnaire_essais_brouillon": 11, "dictionnaire_essais_securisee_echec": 14,
     "pieges_acceptes_brouillon": 3, "pieges_500_brouillon": 3, "pieges_422_securisee": 6,
     "inondation_200_securisee": 60, "inondation_429_securisee": 40,
     "erreur_caracteres_debug_true": 4822, "erreur_caracteres_debug_false": 21,
     "journal_401": 14, "journal_422": 7, "journal_429": 42},
    {"tp": "10", "etapes": "8-16"},
    artefacts=[D10 + "bilan-tp10.md", D10 + "compte-rendu-tp10.md", D10 + "api/main_securisee.py",
               D10 + "api/brouillon.py", D10 + "Dockerfile", D10 + "Dockerfile.mauvais"],
    dossiers=[(D10 + "attaques", "attaques"), (D10 + "tests", "tests")])

# ---------------- TP 11 : applications web et mobile ----------------
D11 = "tp11-projet/"
run("tp11-applications-web-mobile", "api-cors-conteneur",
    dict(BENALI, image="fraude-api:tp11", origines="localhost:8081,localhost:8082"),
    {"probabilite_benali": 0.8899, "cors_origines_autorisees": 2, "cors_origine_9999_refusee": 1},
    {"tp": "11", "trace_application": "e03937dc"},
    artefacts=[D11 + "api/api/main.py", D11 + "api/verifier_cors.py", D11 + "README.md"])
run("tp11-applications-web-mobile", "web-flask",
    {"version_1": "sans bornes", "version_2": "bornes de l'API"},
    {"probabilite_benali": 0.8899, "probabilite_montant_moins5_v1": 0.0011,
     "montant_moins5_refuse_v2": 1},
    {"tp": "11", "etapes": "4-5"}, dossiers=[(D11 + "web_flask", "web_flask")])
run("tp11-applications-web-mobile", "mobile-react-native-service",
    {"parcours": "React Native (Expo)", "delai_ms": 8000},
    {"probabilite_benali": 0.8899, "duree_ms_api_muette": 3021, "cas_reussis": 5},
    {"tp": "11", "etapes": "11-12, 17"},
    artefacts=[D11 + "bilan-tp11.md", D11 + "compte-rendu-tp11.md"],
    dossiers=[(D11 + "app_mobile", "app_mobile")])

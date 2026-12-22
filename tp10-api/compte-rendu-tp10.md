# TP 10 — Construire, déployer et sécuriser l'API REST du modèle : compte rendu

Fil rouge : le dossier de Mme Benali (1800 MAD, 30 mois, 4 opérations, nuit) donne **0,8899** avec Flask, FastAPI, l'API v1, la version sécurisée en HTTPS et le conteneur `fraude-api:securisee`.

## Réponses aux questions

**1. Flask 500 contre FastAPI 422 pour `montant=abc`.**
C'est FastAPI qui aide le développeur de l'application cliente. Le code 422 dit « c'est votre requête qui est fautive », et le corps JSON indique précisément le champ (`loc: ["body","montant"]`) et la raison (`float_parsing`). Flask répond 500, c'est-à-dire « le serveur a planté », avec une page HTML générique : le client ne sait ni que l'erreur vient de lui ni quoi corriger, et il risque de réessayer indéfiniment une requête qui échouera toujours.

**2. Codes 404, 405 et 422 (étape 4).**
- 404 : l'adresse n'existe pas (`POST /predict`, l'ancienne route non versionnée).
- 405 : l'adresse existe mais pas avec cette méthode (`GET /v1/predict` alors qu'elle n'accepte que POST).
- 422 : la route et la méthode sont bonnes, mais le contenu ne respecte pas le schéma (`montant=-5` refusé par `gt=0`, `pays=MA` refusé par `extra="forbid"`).

**3. Médianes de l'étape 6.**
78,2 ms quand le modèle est chargé une seule fois, contre 321,0 ms quand il est rechargé à chaque requête : un rapport d'environ **×4,1**. Les cinq tests de l'étape 5 passent quand même avec `main_lent.py`, car ils vérifient seulement le *résultat* (code HTTP, probabilité, version), qui est identique. Seul un **test de performance ou de charge** (par exemple `tests/charge.py` avec un seuil de latence, du type « p95 < 150 ms ») aurait détecté le problème.

**4. Débits de l'étape 7.**
Avec 20 clients simultanés : 10 req/s pour 1 processus (médiane 1 940 ms), contre 20 req/s pour 2 processus (médiane 982 ms). Avec `--workers 2`, la limite de 60 requêtes par minute **n'est plus respectée exactement**. Le compteur `appels` est un dictionnaire en mémoire, propre à chaque processus : chaque worker compte de son côté, et une même clé peut donc obtenir jusqu'à 2 × 60 = 120 réponses par minute, selon la répartition des connexions. Pour une limite exacte, le compteur doit être partagé (Redis) ou appliqué en amont par une passerelle.

**5. Une clé longue en HTTP.**
Non, elle n'aurait pas été protégée. L'espion lit l'en-tête `X-API-Key` en clair, quelle que soit sa longueur : la clé est volée dès le premier appel. Une clé forte protège contre la *devinette* (étape 10), HTTPS protège contre l'*écoute* (étape 9). Il faut donc **toujours combiner les deux**.

**6. Essais de clé illimités.**
Il faut limiter aussi les **échecs** d'authentification, par adresse IP et non par clé (puisque la clé est justement inconnue). On compte les 401 par IP dans une fenêtre glissante ; au-delà d'un seuil (par exemple 10 échecs par minute), on renvoie 429 ou on bloque temporairement l'IP, avec un délai qui augmente à chaque échec. En production, ce rôle revient plutôt à la passerelle ou au pare-feu applicatif (WAF, fail2ban). Les lignes 401 du journal alimentent une alerte.

**7. `.env` dans `.gitignore` et dans `.dockerignore`.**
Ce sont deux canaux de fuite distincts. `.gitignore` empêche la clé d'entrer dans l'historique Git, qui est partagé et indélébile. `.dockerignore` empêche `COPY` de l'embarquer dans une couche de l'image, qui est distribuée et lisible par toute personne qui la récupère. En production, la clé vient d'un **coffre à secrets** (HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, Secret Kubernetes), injecté au lancement comme variable d'environnement.

**8. Une probabilité pour `nuit = 7`.**
Une erreur 500 se voit : le client sait que quelque chose ne va pas, et l'incident apparaît dans la supervision. Une probabilité renvoyée avec un code 200 est une **erreur silencieuse** : le modèle extrapole hors de son domaine d'apprentissage, et la réponse a l'air valide. L'application va donc agir sur ce verdict (bloquer ou laisser passer une transaction) sans que personne ne s'en aperçoive. C'est aussi une porte d'entrée pour manipuler le verdict avec des entrées choisies.

**9. Qui assure chaque pratique ?**
- **Dans le code de l'API** : 2 (clé d'API vérifiée à temps constant), 4 (validation Pydantic), 5 (limite de débit), 6 (`debug=False`, erreurs discrètes), 8 (journal sans donnée personnelle).
- **Dans le déploiement** : 1 (HTTPS : certificat sur uvicorn ou, en production, sur une passerelle ou Nginx), 3 (secrets injectés par `--env-file` ou par un coffre, `.dockerignore`), 7 (`USER app` dans le Dockerfile, conteneur sans privilèges).
- La pratique 3 est mixte : le code *lit* la clé dans l'environnement, et le déploiement la *fournit*.

## Livrables présents dans `tp10-api/`
- Code : `api/main.py`, `api/main_lent.py`, `api/brouillon.py`, `api/main_securisee.py`, `flask_app.py`, `fastapi_app.py`, `appel.py`, `tests/`, `attaques/`, `Dockerfile`, `Dockerfile.mauvais`, `requirements.txt`, `.gitignore`, `.dockerignore`
- `bilan-tp10.md` : mesures et tableau de sécurité complétés
- `journaux/` : sorties réelles de l'espion (HTTP et HTTPS) et journaux des deux API (exclus de Git)
- Captures d'écran : à faire de votre côté (voir la liste dans l'énoncé)

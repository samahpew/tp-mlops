# TP 10 - Bilan

Mesures relevees le 22/12/2026 sur le poste Windows 11 (Python 3.14, scikit-learn 1.9.1).
Remarque : les mesures de charge visent `127.0.0.1` et non `localhost`. Sous Windows, `localhost`
essaie d'abord IPv6 (`::1`), alors qu'uvicorn n'ecoute qu'en IPv4 : chaque nouvelle connexion
perd environ 2 s avant de basculer, ce qui fausse completement les mesures.

## Mesures (etapes 6 et 7)
| Mesure                          | req/s | mediane    | p95        |
|---------------------------------|-------|------------|------------|
| Modele charge une seule fois    | 12    | 78.2 ms    | 101.2 ms   |
| Modele recharge a chaque appel  | 3     | 321.0 ms   | 444.1 ms   |
| 1 processus, 20 clients         | 10    | 1939.9 ms  | 2842.8 ms  |
| 2 processus, 20 clients         | 20    | 982.1 ms   | 1566.4 ms  |

Rapport etape 6 : 321.0 / 78.2 = x4.1 (le rechargement du fichier de 8 Mo coute ~240 ms par requete).
Rapport etape 7 : debit x2, mediane divisee par 2 avec `--workers 2`.

## Codes HTTP (etape 4)
| Appel                               | Code | Sens                                   |
|-------------------------------------|------|----------------------------------------|
| POST /v1/predict (Mme Benali)       | 200  | succes, probabilite 0.8899             |
| POST /v1/predict montant=-5         | 422  | donnees refusees (greater_than)        |
| POST /v1/predict pays=MA            | 422  | champ inconnu (extra_forbidden)        |
| GET  /v1/predict                    | 405  | bonne adresse, mauvaise methode        |
| POST /predict                       | 404  | adresse inconnue (route non versionnee)|

## Securite (etapes 9 a 16)
| Pratique             | Attaque            | Brouillon                                   | Version securisee                              |
|----------------------|--------------------|---------------------------------------------|------------------------------------------------|
| 1 HTTPS              | espion             | cle `X-API-Key: admin` et dossier lus en clair | octets chiffres (16 03 01 ..., 17 03 03 ...)   |
| 2 Cle d'API          | dictionnaire       | cle trouvee en 11 essais ('admin')          | 14 essais, 14 x 401 : echec                    |
| 3 Secrets            | docker history     | `ENV API_KEY=k3y-ex3mple-2026` + printenv   | aucune ligne, printenv vide (code 1)           |
| 4 Validation         | entrees piegees    | 3 x 200 absurdes (-5000 -> 0.0011, nuit=7 -> 0.8899, role=admin) + 3 x 500 | 6 x 422 avant le modele |
| 5 Limite de debit    | 100 requetes       | 100 x 200 en 6.5 s                          | 60 x 200 + 40 x 429 en 7.4 s                   |
| 6 Erreurs discretes  | montant = abc      | debug=True : 500, 4822 caracteres (chemin, ligne, bibliotheques) ; debug=False : 500, 21 caracteres | 422, 151 caracteres, aucune trace |
| 7 Sans privileges    | touch dans models/ | whoami = root, modele_pirate.pkl cree       | whoami = app, Permission denied                |
| 8 Journal            | lecture des logs   | `cle=admin donnees={...}` en clair          | id, version, proba, duree ; 14 x 401, 7 x 422, 42 x 429 visibles ; cle jamais ecrite |

## Ecarts avec l'enonce
- Tests (etape 5) : `python -m pytest -q` -> 5 passed in 7.00s.
- Certificat HTTPS : genere par `creer_certs.py` (trustme n'etait pas encore installe ;
  `python -m trustme -d certs` fonctionne maintenant aussi) (bibliotheque
  cryptography, memes fichiers `certs/server.pem`, `certs/server.key`, `certs/client.pem`).
- `appel.py` : si `certs/client.pem` n'existe pas encore (etapes 1 a 7), la verification TLS
  par defaut est utilisee, sinon requests refuse de demarrer.

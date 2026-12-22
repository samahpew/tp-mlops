# TP 11 - Bilan
Parcours mobile : React Native (Expo)     Appareil : navigateur (npm run web, port 8081)
Mesures et sorties reelles du 22/12/2026. Les lignes marquees "A FAIRE" demandent Django,
Expo ou un telephone, qui n'etaient pas installes ou disponibles pendant la seance.

## Contrat (etape 3)
| Champ envoye | Type  | Bornes               |   | Champ renvoye  | Type   |
|--------------|-------|----------------------|---|----------------|--------|
| montant      | float | > 0 et <= 1 000 000  |   | fraude         | bool   |
| anciennete   | int   | 0 a 600 (mois)       |   | probabilite    | float  |
| freq_24h     | int   | 0 a 500              |   | version_modele | str    |
| nuit         | int   | 0 ou 1               |   | id_requete     | str    |
Champ inconnu refuse (extra="forbid"). En-tete obligatoire : X-API-Key.
Codes : 200 succes ; 401 cle absente ou invalide ; 422 donnees refusees ; 429 plus de 60 requetes/min.
Adresse du poste : 172.20.10.2 -> GET http://172.20.10.2:8000/health = 200 OK.

## CORS (etape 2)
| Origine               | API avec .env | API sans ORIGINES_WEB |
|-----------------------|---------------|-----------------------|
| http://localhost:8081 | 200 autorisee | 400 REFUSEE           |
| http://localhost:8082 | 200 autorisee | 400 REFUSEE           |
| http://localhost:9999 | 400 REFUSEE   | 400 REFUSEE           |

## Flask et Django (etapes 4 a 9)
| Test                      | Flask v1                          | Flask v2                     | Django |
|---------------------------|-----------------------------------|------------------------------|--------|
| Mme Benali                | Fraude probable : 0.8899          | Fraude probable : 0.8899     | A FAIRE (attendu : 0,8899 + modele 1.0.0 + reference) |
| montant = -5              | Transaction normale : 0.0011 (!)  | Valeur hors bornes : montant | A FAIRE (attendu : "Assurez-vous que cette valeur est superieure ou egale a 0.01.") |
| montant = abc             | Tous les champs doivent etre des nombres. | idem                 | -      |
| API arretee               | (sans objet)                      | (sans objet)                 | A FAIRE (attendu : "Service de prediction indisponible, reessayez plus tard.") |

## Couche service sans ecran (etape 12, node essai.mjs)
| Cas                 | Message / resultat                                       | Duree   |
|---------------------|----------------------------------------------------------|---------|
| 1. dossier Benali   | fraude=true probabilite=0.8899 version=1.0.0 ref=6a2a2131 | 244 ms  |
| 2. montant = -5     | Donnees saisies invalides.                               | 13 ms   |
| 3. mauvaise cle     | Application non autorisee.                               | 8 ms    |
| 4. API arretee      | Pas de connexion au service.                             | 7 ms    |
| 5. API muette (3 s) | Le service ne repond pas, reessayez.                     | 3021 ms |

## Plan de tests (etape 17)
| # | Test                  | Message attendu                         | Obtenu                                    | Capture |
|---|-----------------------|-----------------------------------------|-------------------------------------------|---------|
| 1 | Mme Benali            | verdict, 0.8899, version, reference     | fraude=true 0.8899 1.0.0 ref=e9966ee7 (conteneur) | couche service ; ecran A FAIRE |
| 2 | montant = -5          | Donnees saisies invalides.              | Donnees saisies invalides.                | couche service |
| 3 | mauvaise cle          | Application non autorisee.              | Application non autorisee.                | couche service |
| 4 | conteneur arrete      | Pas de connexion / Service indisponible | Pas de connexion au service. (docker stop) ; Django A FAIRE | couche service |
| 5 | API muette            | Le service ne repond pas, reessayez.    | Le service ne repond pas, reessayez. (3 s) | couche service |
| 6 | sans CORS (web)       | Pas de connexion au service.            | pre-verification refusee : OPTIONS 400, "origines ... : AUCUNE" | journal sans-cors ; console navigateur A FAIRE |
| 7 | Django, montant -5    | refuse, aucune ligne dans le journal    | A FAIRE                                   |         |
| 8 | mode avion (tel.)     | Pas de connexion au service.            | A FAIRE (telephone)                       |         |

## Trace (etape 16)
Reference application : e03937dc     Reference Django : A FAIRE
Lignes du journal (docker logs fraude-tp11) :
    2026-12-22 09:20:07,125 INFO prediction id=e03937dc version=1.0.0 proba=0.8899 duree_ms=86.4
    INFO: 172.17.0.1:34754 - "OPTIONS /v1/predict HTTP/1.1" 200 OK     (appel navigateur : pre-verification CORS)
    2026-12-22 09:20:08,027 INFO prediction id=03d5420d version=1.0.0 proba=0.8899 duree_ms=96.5

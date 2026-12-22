# TP 11 — Applications web et mobile pour le modèle : compte rendu

Parcours mobile choisi : **React Native (Expo)**. Fil rouge : Mme Benali obtient **0,8899** avec l'API uvicorn, le site Flask, la couche service mobile et l'API conteneurisée `fraude-api:tp11`.

## Réponses aux questions

**1. Flask v1 : -5 donne un verdict.**
Le modèle est une fonction mathématique : il reçoit 4 nombres et renvoie une probabilité, quels qu'ils soient. Il ne sait pas qu'un montant négatif n'existe pas ; il a simplement été entraîné sur des montants positifs, et pour -5 il extrapole (0,0011, « transaction normale »). La vérification des données doit donc se faire **avant** le modèle. Elle se fait maintenant à quatre endroits :
- dans l'API (schéma Pydantic `Field(gt=0, le=...)`, `extra="forbid"`), qui est le rempart final ;
- dans le site Flask v2 (dictionnaire `BORNES`) ;
- dans le formulaire Django (`min_value` / `max_value`), et même dans le navigateur grâce aux attributs `min`/`max` générés ;
- côté mobile, la saisie est envoyée telle quelle et c'est le 422 de l'API qui produit « Donnees saisies invalides. ».

**2. Le modèle dans le site, ou l'API ?**
Avec Flask, le modèle est *copié* dans le site. Une nouvelle version oblige à recopier `model.pkl` et à redéployer chaque application (site, mobile, guichet…), à garder les mêmes bornes partout, et pendant la transition plusieurs versions du modèle coexistent sans contrôle. Avec Django, le site n'a pas de modèle : on redéploie **une seule** API (le champ `version_modele` change dans les réponses), et toutes les applications en profitent sans être modifiées. Le prix à payer est un appel réseau, et une panne de l'API se voit dans le site (d'où le message « Service de prediction indisponible »).

**3. Les fichiers Django.**
`models.py` décrit la table `Verification` de la base. `forms.py` décrit les champs et leurs bornes, que Django valide. `views.py` contient la fonction de la page : validation du formulaire, appel de l'API, enregistrement. `urls.py` associe une adresse à une vue (`""` → `verifier`, `admin/` → administration). `admin.py` affiche l'historique dans l'administration.
La base du site garde les **données du dossier** (montant, ancienneté, fréquence, nuit) avec le verdict et la référence ; le journal de l'API ne garde que l'identifiant, la version, la probabilité et la durée. C'est voulu : l'API est un service partagé dont les journaux sont lus par beaucoup de monde (supervision, exploitation), elle n'a donc pas à conserver de données personnelles. Le site métier, lui, a besoin de l'historique de ses clients, avec un accès protégé par le compte d'administration. La référence `id_requete` relie les deux sans dupliquer les données.

**4. CORS.**
CORS est une règle **du navigateur** : une page chargée depuis `http://localhost:8081` qui appelle `http://localhost:8000` fait une requête vers une autre origine. Le navigateur envoie d'abord une pré-vérification (`OPTIONS`) et ne laisse passer l'appel que si l'API répond `Access-Control-Allow-Origin` avec cette origine. Le site Django appelle l'API de serveur à serveur avec `requests`, et une application installée sur un téléphone n'est pas une page web : dans ces deux cas, aucun navigateur n'applique la règle. Pour une nouvelle page sur le port 8090, on ajoute `http://localhost:8090` à `ORIGINES_WEB` dans `api/.env`, puis on **redémarre** l'API (ou on relance le conteneur), et on vérifie avec `verifier_cors.py`. On ne modifie jamais l'application.

**5. `localhost` et `10.0.2.2`.**
Dans l'émulateur Android, `localhost` désigne l'émulateur lui-même, pas le poste. `10.0.2.2` est l'alias que l'émulateur donne au poste ; cette adresse n'existe nulle part ailleurs, si bien que dans Chrome l'appel attend jusqu'au délai puis échoue. `kIsWeb` vaut `true` quand l'application Flutter tourne dans un navigateur : `config.dart` choisit alors `localhost`, et sinon `10.0.2.2`. Sur un vrai téléphone, on met l'adresse IP du poste sur le wifi (ici `http://172.20.10.2:8000`), avec l'API lancée en `--host 0.0.0.0` et le port 8000 autorisé dans le pare-feu.

**6. Tester la couche service d'abord.**
La couche service est le seul endroit qui parle à l'API. En la testant seule (`node essai.mjs`), on vérifie les cinq situations (succès, 422, 401, API arrêtée, API muette) de façon reproductible et en quelques secondes, sans interface, sans navigateur et sans cliquer. Si un bug apparaît ensuite dans l'écran, on sait qu'il ne vient pas de la communication. Sans délai d'attente, au cas 5, `fetch` attendrait indéfiniment la réponse du serveur muet : le bouton resterait grisé avec la roue de chargement, l'écran serait bloqué sans message et l'utilisateur ne pourrait rien faire. Mesuré ici : 3 014 ms puis « Le service ne repond pas, reessayez. ».

**7. Les quatre états de l'écran.**
1) formulaire (repos), 2) chargement (`enCours`), 3) résultat, 4) erreur. Le bouton est désactivé pendant l'appel pour éviter les doubles envois : un double clic enverrait deux prédictions (deux lignes dans le journal, deux décomptes pour la limite de 60/min) et les deux réponses pourraient arriver dans le désordre. Le bouton désactivé montre aussi à l'utilisateur que la demande est en cours.

**8. Passage d'uvicorn au conteneur sans toucher aux applications.**
C'est le **contrat** qui l'a permis : même adresse (`localhost:8000`, port publié par `-p 8000:8000`), même route `/v1/predict`, même en-tête `X-API-Key`, mêmes champs en entrée et en sortie. Le même fichier `.env` a été fourni au conteneur par `--env-file`, donc la clé et les origines CORS n'ont pas changé. Les applications ne dépendent que du contrat, jamais de la façon dont l'API est déployée.

**9. La clé `cle-app-mobile-tp11`.**
Elle reste secrète uniquement côté **serveur** : Django la lit dans `.env`, et le navigateur ne la voit jamais. Dans une application mobile ou web, elle est embarquée dans le code livré : n'importe qui peut l'extraire de l'APK ou la lire dans les outils de développement du navigateur. Elle *identifie* l'application, elle ne l'*authentifie* pas. Pour une application grand public, il faut authentifier l'**utilisateur** (OAuth2 / OpenID Connect avec des jetons JWT de courte durée), éventuellement passer par un serveur intermédiaire (backend-for-frontend) qui seul détient la clé, et conserver une limite de débit par utilisateur, voire une attestation de l'application (Play Integrity, App Attest).

**10. HTTP en clair refusé par Android.**
Côté API : la servir en **HTTPS** avec un certificat reconnu (passerelle, Nginx ou fournisseur cloud), sur un vrai nom de domaine, et mettre à jour `ORIGINES_WEB` avec les origines HTTPS de production. Côté application : retirer `android:usesCleartextTraffic="true"` du manifeste, remplacer l'adresse de `config` par `https://…`, ne plus utiliser `10.0.2.2` ni une IP locale, et garder la permission `INTERNET`.

## Ce qui reste à faire sur votre poste
- **Django (étapes 6 à 9)** : les fichiers sont écrits (`web_django/`) mais Django n'est pas installé. Il faut lancer `pip install django`, puis `cd web_django`, `python manage.py check`, `makemigrations fraude`, `migrate`, `createsuperuser`, et `runserver 8090` (le port 8080 est pris par Airflow). Jouer ensuite les 5 tests de l'étape 9 et les tests 4 et 7 du plan.
- **Écran Expo (étapes 10, 13, 14)** : depuis `tp11-projet`, lancer `.\installer_app_mobile.ps1`, puis `npm run web`. Faire les captures des 4 états et les tests 1 à 6 depuis l'écran.
- **Captures d'écran** : sites Flask et Django, administration, écran mobile.
- Test 8 (mode avion) : seulement avec un téléphone et Expo Go.

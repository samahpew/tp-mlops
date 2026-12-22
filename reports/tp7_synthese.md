| Critere | Prefect | Node-RED | Integration continue (GitHub Actions, GitLab CI) |
|---|---|---|---|
| Ce qui declenche l'execution | Une planification (cron), un clic dans l'interface ou un appel d'API | Une minuterie, un clic sur un bouton, un message ou une erreur | Un evenement Git : push, pull request |
| Qui peut la modifier | Un developpeur Python (le workflow est du code) | Un profil metier, a la souris, sans code | Les developpeurs qui ont acces au depot |
| En cas d'echec | La tache est reessayee puis l'execution passe en rouge dans l'interface | Un noeud catch rattrape l'erreur et peut ecrire un journal ou alerter | La verification echoue et bloque la fusion du code |
| Versionnement | Le fichier .py dans Git | Export JSON (flows.json) dans Git | Le fichier de configuration dans Git |
| Adapte a | Des traitements recurrents et observables : reentrainement, etapes de donnees | Brancher des evenements sur des actions, surveiller un service | Valider le code a chaque modification : tests, controle de qualite |

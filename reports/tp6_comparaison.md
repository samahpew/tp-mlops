| Critere | Manuel (TP 3) | H2O AutoML | FLAML |
|---|---|---|---|
| F1 sur le jeu test | 0.8669 | 0.8613 | 0.8359 |
| Modele retenu | foret 300 | StackedEnsemble_AllModels_ | lgbm |
| Latence mediane | non mesuree | 502.6 ms (p95 570.7) | 18.5 ms (p95 30.9) |
| Taille du modele | 8.1 Mo | 5.4 Mo | 44 Ko |
| Dependances en prod | Python | Python + Java + serveur H2O | Python |
| Explicabilite | a completer | a completer | a completer |

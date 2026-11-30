| Versão                        | Algoritmo           |   AUC validação | Hiperparâmetros                                                  |
|:------------------------------|:--------------------|----------------:|:-----------------------------------------------------------------|
| Terreno                       | Regressão logística |           0,636 | C=10                                                             |
| Terreno                       | Árvore de decisão   |           0,637 | max_depth=5, min_samples_leaf=20                                 |
| Terreno                       | Random Forest       |           0,663 | max_depth=10, min_samples_leaf=10, max_features=sqrt             |
| Terreno                       | XGBoost             |           0,663 | n_estimators=300, learning_rate=0,03, max_depth=2, subsample=0,8 |
| Terreno + geologia            | Regressão logística |           0,719 | C=10                                                             |
| Terreno + geologia            | Árvore de decisão   |           0,700 | max_depth=5, min_samples_leaf=20                                 |
| Terreno + geologia            | Random Forest       |           0,736 | max_depth=sem limite, min_samples_leaf=10, max_features=sqrt     |
| Terreno + geologia            | XGBoost             |           0,732 | n_estimators=300, learning_rate=0,03, max_depth=2, subsample=0,8 |
| Terreno + altitude            | Regressão logística |           0,698 | C=10                                                             |
| Terreno + altitude            | Árvore de decisão   |           0,785 | max_depth=5, min_samples_leaf=20                                 |
| Terreno + altitude            | Random Forest       |           0,798 | max_depth=5, min_samples_leaf=5, max_features=0,5                |
| Terreno + altitude            | XGBoost             |           0,800 | n_estimators=300, learning_rate=0,03, max_depth=2, subsample=0,8 |
| Terreno + altitude + geologia | Regressão logística |           0,766 | C=10                                                             |
| Terreno + altitude + geologia | Árvore de decisão   |           0,783 | max_depth=5, min_samples_leaf=20                                 |
| Terreno + altitude + geologia | Random Forest       |           0,809 | max_depth=5, min_samples_leaf=1, max_features=0,5                |
| Terreno + altitude + geologia | XGBoost             |           0,802 | n_estimators=300, learning_rate=0,03, max_depth=2, subsample=0,8 |

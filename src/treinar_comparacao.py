import os

import joblib
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV, GroupKFold, GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

BASE = "data/processed/base_modelagem_geo.csv"
SAIDA = "outputs/comparacao"
PASTA_MODELOS = "modelos"
BLOCO = 2000
SEED = 42
METRICA = "roc_auc"

TERRENO = ["declividade", "norte", "leste", "curvatura", "twi", "acum_log"]
GEOLOGIA = ["geo_barreiras", "geo_gnaisses", "geo_granitoides"]
VERSOES = {
    "terreno": TERRENO,
    "terreno_geo": TERRENO + GEOLOGIA,
    "altitude": ["altitude"] + TERRENO,
    "altitude_geo": ["altitude"] + TERRENO + GEOLOGIA,
}

os.makedirs(SAIDA, exist_ok=True)
os.makedirs(PASTA_MODELOS, exist_ok=True)
base = pd.read_csv(BASE)
y = base["classe"]
blocos = (base["x"] // BLOCO).astype(int).astype(str) + "_" + (base["y"] // BLOCO).astype(int).astype(str)

# Mesmo sorteio de blocos da versão entregue: o conjunto de teste é o mesmo
idx_train, idx_test = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED).split(base, y, blocos))
treino, teste = base.iloc[idx_train], base.iloc[idx_test]
y_train, y_test, g_train = y.iloc[idx_train], y.iloc[idx_test], blocos.iloc[idx_train]
cv = GroupKFold(n_splits=4)
print(f"treino: {len(treino)} | teste: {len(teste)}")


def pipeline(modelo):
    return Pipeline([("scaler", StandardScaler()), ("modelo", modelo)])


MODELOS = {
    "Regressão logística": (
        pipeline(LogisticRegression(max_iter=5000)),
        {"modelo__C": [0.001, 0.01, 0.1, 1, 10]},
    ),
    "Árvore de decisão": (
        pipeline(DecisionTreeClassifier(random_state=SEED)),
        {"modelo__max_depth": [2, 3, 5, 8, None],
         "modelo__min_samples_leaf": [1, 5, 10, 20]},
    ),
    "Random Forest": (
        pipeline(RandomForestClassifier(n_estimators=300, random_state=SEED, n_jobs=-1)),
        {"modelo__max_depth": [3, 5, 10, None],
         "modelo__min_samples_leaf": [1, 5, 10],
         "modelo__max_features": ["sqrt", 0.5]},
    ),
    "XGBoost": (
        pipeline(XGBClassifier(random_state=SEED, n_jobs=-1, eval_metric="logloss")),
        {"modelo__n_estimators": [100, 300],
         "modelo__learning_rate": [0.03, 0.1],
         "modelo__max_depth": [2, 4, 6],
         "modelo__subsample": [0.8, 1.0]},
    ),
}


def metricas(modelo, X, y):
    pred = modelo.predict(X)
    return {
        "AUC-ROC": roc_auc_score(y, modelo.predict_proba(X)[:, 1]),
        "Precisão (macro)": precision_score(y, pred, average="macro", zero_division=0),
        "Recall (macro)": recall_score(y, pred, average="macro"),
        "F1 (macro)": f1_score(y, pred, average="macro"),
        "Acurácia": accuracy_score(y, pred),
    }


hiperparametros, resultados, importancias = [], [], []
for versao, fatores in VERSOES.items():
    X_train, X_test = treino[fatores], teste[fatores]
    finais = {"Baseline": pipeline(DummyClassifier(strategy="constant", constant=1)).fit(X_train, y_train)}

    for nome, (pipe, grade) in MODELOS.items():
        busca = GridSearchCV(pipe, grade, cv=cv, scoring=METRICA, refit=False, n_jobs=-1)
        busca.fit(X_train, y_train, groups=g_train)
        finais[nome] = clone(pipe).set_params(**busca.best_params_).fit(X_train, y_train)
        hiperparametros.append({"versão": versao, "algoritmo": nome,
                                "AUC validação": round(busca.best_score_, 3), **busca.best_params_})
        print(f"{versao:<13} {nome:<20} AUC validação = {busca.best_score_:.3f}")

    for nome, modelo in finais.items():
        linha = {"versão": versao, "algoritmo": nome, **metricas(modelo, X_test, y_test)}
        for municipio in teste["municipio"].unique():
            filtro = (teste["municipio"] == municipio).to_numpy()
            linha[f"AUC {municipio}"] = roc_auc_score(y_test[filtro], modelo.predict_proba(X_test[filtro])[:, 1])
        resultados.append(linha)

    algoritmos = [n for n in finais if n != "Baseline"]
    for nome in algoritmos:
        imp = permutation_importance(finais[nome], X_train, y_train, scoring=METRICA,
                                     n_repeats=30, random_state=SEED, n_jobs=-1).importances_mean
        importancias += [{"versão": versao, "algoritmo": nome, "fator": f, "importância": v}
                         for f, v in zip(fatores, imp)]

    fig, eixos = plt.subplots(1, 4, figsize=(16, 4))
    for ax, nome in zip(eixos, algoritmos):
        ConfusionMatrixDisplay(confusion_matrix(y_test, finais[nome].predict(X_test)),
                               display_labels=["Ausência", "Presença"]).plot(ax=ax, cmap="Blues", colorbar=False)
        ax.set_title(nome)
        ax.grid(False)
    plt.tight_layout()
    plt.savefig(f"{SAIDA}/matrizes_confusao_{versao}.png", dpi=150)
    plt.close()

    tabela_imp = pd.DataFrame(importancias).query("versão == @versao")
    fig, eixos = plt.subplots(1, 4, figsize=(16, 4))
    for ax, nome in zip(eixos, algoritmos):
        tabela_imp[tabela_imp["algoritmo"] == nome].set_index("fator")["importância"].sort_values().plot.barh(ax=ax, title=nome)
        ax.set_xlabel("Queda média do AUC (treino)")
    plt.tight_layout()
    plt.savefig(f"{SAIDA}/importancia_{versao}.png", dpi=150)
    plt.close()

    joblib.dump({"modelos": finais, "fatores": fatores}, f"{PASTA_MODELOS}/{versao}.joblib", compress=3)

pd.DataFrame(hiperparametros).to_csv(f"{SAIDA}/hiperparametros.csv", index=False)
pd.DataFrame(importancias).to_csv(f"{SAIDA}/importancia_permutacao.csv", index=False)
tabela = pd.DataFrame(resultados)
tabela.round(3).to_csv(f"{SAIDA}/metricas_teste.csv", index=False)

print("\nAUC no teste (blocos nunca vistos):")
print(tabela.pivot(index="versão", columns="algoritmo", values="AUC-ROC").loc[list(VERSOES)].round(3).to_string())
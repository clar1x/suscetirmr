# Modelos treinados

Um arquivo por versão de fatores, cada um com os quatro algoritmos (regressão logística, árvore de decisão, Random Forest e XGBoost) e um baseline:

| Arquivo | Fatores |
|---|---|
| `terreno.joblib` | declividade, orientação (norte e leste), curvatura, TWI e fluxo acumulado |
| `terreno_geo.joblib` | os de terreno + frações de Barreiras, gnaisses e granitoides |
| `altitude.joblib` | os de terreno + altitude |
| `altitude_geo.joblib` | os de terreno + altitude + geologia |

Cada arquivo é um dicionário com `modelos` (um `Pipeline` do scikit-learn por algoritmo, com padronização e classificador) e `fatores` (a ordem das colunas). Os modelos guardam apenas coeficientes, regras e árvores, e não contêm os registros de treino nem as suas posições.

```python
import joblib

arquivo = joblib.load("modelos/terreno_geo.joblib")
modelo = arquivo["modelos"]["XGBoost"]
indice = modelo.predict_proba(X[arquivo["fatores"]])[:, 1]
```

Os arquivos `.joblib` são serializações do Python (pickle): carregue-os apenas de fontes confiáveis. Os modelos `modelos_com_altitude.joblib` e `modelos_sem_altitude.joblib` pertencem à versão 1.0 (etiqueta `v1.0-capstone`).
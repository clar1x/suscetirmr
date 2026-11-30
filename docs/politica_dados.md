# Política de dados

## Princípio

O código, os modelos treinados, os mapas de suscetibilidade e os demais resultados do projeto são abertos. A única restrição é aos registros de deslizamentos usados no treinamento, que não podem ser disponibilizados para download nem exibidos, em nenhuma forma.

## Conteúdo aberto

- Código-fonte do pipeline, dos scripts e do WebGIS.
- Modelos treinados (regressão logística, árvore de decisão, Random Forest e XGBoost, em quatro versões de fatores) e seus hiperparâmetros.
- Mapas de suscetibilidade e as camadas exibidas no WebGIS.
- Gráficos SHAP e de importância, métricas de desempenho e documentação metodológica. Os gráficos são imagens agregadas, sem coordenadas nem tabelas por ponto.
- A distribuição percentual dos registros por classe de suscetibilidade, sem exibir os pontos.
- Dados públicos de entrada (MDT PE3D/APAC, limites do IBGE, geologia e setores de risco do Serviço Geológico do Brasil) e os fatores derivados deles.

## Dados públicos de terceiros

A geologia (Geodiversidade da Região Metropolitana do Recife, SGB, 2020) e a setorização de risco de Jaboatão dos Guararapes (SGB, 2019) são dados públicos e são usados com atribuição. No WebGIS, a camada dos setores de risco mostra apenas o grau de risco, o tipo de processo, a situação, o ano e o bairro. Não são publicados os nomes das ruas, as descrições de campo nem as contagens de pessoas e edificações de cada setor; as contagens aparecem no relatório apenas como totais agregados e como estimativas do SGB.

## Conteúdo restrito

Não publicar, exibir no mapa nem disponibilizar para download:

- Os registros de deslizamentos: pontos e polígonos das ocorrências, coordenadas, endereços e identificadores.
- Qualquer subconjunto ou amostra desses registros, em qualquer formato.
- As tabelas de modelagem (`base_modelagem*.csv` e `*.gpkg`) e a amostra de registros, assim como qualquer tabela com a posição dos registros ou com os valores dos fatores, inclusive os geológicos, nos pontos de ocorrência ou de ausência, pois permitem reencontrar a localização cruzando com os rasters.
- Anexos de issues, pull requests e releases que contenham esse conteúdo.

## Critério para produtos derivados

Os produtos derivados só são divulgados se não permitirem a identificação ou a reconstrução dos registros restritos. Mapas em classes, gráficos agregados, percentuais por classe e modelos que guardam apenas coeficientes, regras e árvores (regressão logística, árvore de decisão, Random Forest e XGBoost) atendem a esse critério. Tabelas por ocorrência, não. Modelos que armazenam amostras de treino dentro de si, como KNN e SVM, não devem ser publicados, e por isso não foram usados.

## Revisão antes da publicação

Antes de cada commit, verificar os arquivos e as saídas incluídas (`git status` e `git diff --cached --name-only`). O comando abaixo não deve imprimir nenhum nome de arquivo:

```bash
git diff --cached --name-only | grep -Ei '(^data/|\.shp$|\.dbf$|\.gpkg$|\.tif$|\.csv$|base_modelagem|amostra_deslizamentos)'
```

A mesma revisão se aplica a anexos de issues, pull requests e releases.

O `.gitignore` é uma proteção complementar e não impede a publicação de arquivos já rastreados pelo Git.
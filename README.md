# SuscetiRMR

Suscetibilidade a deslizamentos em Recife e Jaboatão dos Guararapes (PE): comparação de algoritmos de aprendizado de máquina (regressão logística, árvore de decisão, Random Forest e XGBoost), com fatores de terreno e geologia, interpretação por SHAP e um WebGIS em que o visitante escolhe o algoritmo e os fatores.

Autora: Clara Cavalcante Silva de Oliveira, Geógrafa e Mestranda em Geotecnia, 2026.
Projeto final (Capstone) do Future Tech Leaders Brasil, Space Tech Bootcamp 2026.

**WebGIS:** [_Mapa_](https://clar1x.github.io/suscetirmr/mapa/) | **Relatório:** [_Página do projeto_](https://clar1x.github.io/suscetirmr/)

## Objetivo

- **Problema:** a ocupação de encostas urbanas e os deslizamentos desafiam o planejamento territorial da Região Metropolitana do Recife (RMR).
- **Tarefa:** classificação supervisionada binária (presença de deslizamento × não ocorrência presumida) a partir de fatores derivados de um modelo digital de terreno e da geologia.
- **Objetivo específico:** desenvolver e comparar modelos de suscetibilidade, medir o ganho de incorporar a geologia e a altitude, examinar a contribuição das variáveis com SHAP e disponibilizar os mapas resultantes em um WebGIS.
- **Escopo.** O recorte inicial contempla Recife e Jaboatão dos Guararapes, os municípios para os quais havia registros históricos de deslizamentos disponíveis para este trabalho. A expansão para a RMR inteira depende de novos registros.

O produto é um mapa de **suscetibilidade**. Ele não substitui análises de risco, que consideram exposição e vulnerabilidade, nem avaliações geotécnicas locais ou sistemas de alerta. O projeto se relaciona aos ODS 11 (Cidades e Comunidades Sustentáveis) e 13 (Ação Contra a Mudança Global do Clima).

## Estrutura do repositório

```
docs/              relatório (index.qmd), política de dados e WebGIS (docs/mapa/)
src/               scripts do pipeline (amostragem, fatores, treino, SHAP, mapas, WebGIS)
src/exploratorio/  scripts de inspeção usados na análise exploratória
scripts/           mosaico do MDT com GDAL
modelos/           modelos treinados (4 algoritmos por versão de fatores)
data/              dados de entrada e intermediários (não versionado)
outputs/           métricas, gráficos e mapas gerados (não versionado)
pyproject.toml, uv.lock   dependências
```

## Acesso aos dados

O código, os modelos treinados, os mapas e os demais resultados são abertos. Os registros históricos de deslizamentos usados no treinamento têm acesso restrito: não são exibidos nem disponibilizados para download em nenhuma forma (original, amostra, subconjuntos ou tabelas com os valores nos pontos). Detalhes em [docs/politica_dados.md](docs/politica_dados.md).

| Dado | Uso | Acesso |
|---|---|---|
| Registros históricos de deslizamentos (pontos) | presenças | Restrito |
| MDT PE3D/APAC, 1 m (produzido entre 2014 e 2016) | fatores de terreno | Público ([serviço PE3D](https://www.gov.br/en/state-services/servico_estadual?id=14370)) |
| Limites municipais, IBGE (malha 2024) | recorte e ausências | Público ([Malhas Territoriais](https://ibge.gov.br/geociencias/organizacao-do-territorio/estrutura-territorial/15774-malhas.html)) |
| Geodiversidade da RMR, SGB (2020, 1:100.000) | fatores geológicos | Público ([RIGEO](https://rigeo.sgb.gov.br/), [GeoSGB](https://geosgb.sgb.gov.br/)) |
| Setorização de risco de Jaboatão, SGB (2019) | validação externa e camada de contexto | Público ([RIGEO](https://rigeo.sgb.gov.br/)) |
| Modelos treinados (`modelos/`) | previsão do índice de suscetibilidade | Aberto |
| Mapas, camadas do WebGIS e gráficos SHAP | produto final | Aberto |

Layout esperado em `data/` (não versionado):

```
data/raw/inventario/    shapefiles dos registros de deslizamentos (restrito)
data/raw/ibge/          PE_Municipios_2024.shp
data/raw/mdt/           mdt_rec_jab_5m.tif (mosaico do MDT, gerado por scripts/mosaico_mdt.sh)
data/raw/geologia/      SIG-RMR/ (Geodiversidade da RMR, SGB)
data/raw/risco/jaboatao/Shapefile/Setores.shp   (setores de risco, SGB)
data/processed/         gerado pelos scripts
```

### Reprodução sem o inventário

Quem não tem acesso ao inventário consegue regenerar os fatores a partir do MDT e da geologia públicos e aplicar os modelos publicados:

```bash
uv run python src/derivar_fatores.py
uv run python src/derivar_fatores_geologia.py
```

O script `src/mapear_comparacao.py` lê a base de modelagem apenas para calcular o limiar do relevo plano (1,5°); sem a base, substitua esse cálculo por `limiar_plano = 1.5` e rode o script, que aplica os modelos de `modelos/` aos fatores. Os arquivos `.joblib` são serializações do Python (pickle): carregue-os apenas de fontes confiáveis.

## Instalação

Pré-requisitos: Git, [uv](https://docs.astral.sh/uv/) e GDAL de linha de comando (`sudo apt install gdal-bin`).

```bash
git clone https://github.com/clar1x/suscetirmr.git
cd suscetirmr
uv sync
```

## Como executar e reproduzir

Cada etapa lê a saída da anterior. O pipeline completo exige os registros restritos.

```bash
bash scripts/mosaico_mdt.sh data/raw/mdt/mdt_rec_jab_5m.tif <pasta_mdt_recife> <pasta_mdt_jaboatao>
uv run python src/amostragem.py
uv run python src/derivar_fatores.py
uv run python src/derivar_fatores_geologia.py
uv run python src/montar_base.py
uv run python src/montar_base_geologia.py
uv run python src/eda_base.py
uv run python src/eda_figuras.py
uv run python src/ablacao_geologia.py
uv run python src/treinar_comparacao.py
uv run python src/setores_risco.py
uv run python src/mapear_comparacao.py
uv run python src/validar_comparacao.py
uv run python src/shap_comparacao.py
uv run python src/exportar_relevo.py
uv run python src/exportar_webgis.py
uv run python src/tabelas_relatorio.py
quarto render docs/index.qmd
uv run python -m http.server 8000 --directory docs/mapa
```

Os caminhos de entrada ficam no bloco de configuração no início de cada script. As sementes aleatórias são fixas (`SEED = 42`), então a amostra e os modelos são reproduzíveis.

## Metodologia (resumo)

1. **Amostragem.** Registros de deslizamentos de 2010 a 2025 em Recife e Jaboatão, sem duplicatas (10 m), com no máximo 5 por célula de 250 m e distância mínima de 25 m (1.500 presenças).
2. **Fatores de terreno.** Derivados do MDT (mosaico reamostrado para 5 m): altitude, declividade, orientação (componentes norte e leste), curvatura, TWI e fluxo acumulado (log). Declividade e orientação seguem o método visto no curso (`xarray-spatial`) e o fluxo segue `pysheds`. Extraídos como média numa janela de 45 m, para atenuar a imprecisão posicional dos pontos.
3. **Fatores geológicos.** Do mapa Geodiversidade da RMR (SGB, 1:100.000), três grupos: Formação Barreiras, gnaisses e granitoides, usados como frações da janela de 45 m, o que respeita a escala do mapa e suaviza a incerteza dos contatos. O relevo e o colúvio do SGB foram testados e não acrescentaram informação além da geologia.
4. **Ausências.** 1.500 pontos sorteados por município, na mesma quantidade das presenças, em pixels com MDT válido e a pelo menos 100 m de qualquer presença.
5. **Modelos.** Regressão logística, árvore de decisão, Random Forest e XGBoost em `Pipeline` com padronização, baseline `DummyClassifier` e `GridSearchCV` (AUC-ROC), no roteiro da aula de Machine Learning I, em quatro versões de fatores: terreno, terreno + geologia, terreno + altitude e terreno + altitude + geologia.
6. **Validação espacial.** Blocos de 2 km: 20% dos blocos reservados para teste (usado só na avaliação final e não no ajuste dos hiperparâmetros) e validação cruzada em 4 folds por bloco (`GroupKFold`), que faz o papel do `TimeSeriesSplit` da aula (Roberts et al., 2017). A inclusão dos fatores geológicos foi decidida por uma ablação com validação cruzada espacial repetida, só no treino.
7. **Interpretação.** SHAP (`TreeExplainer` nos algoritmos de árvores e `LinearExplainer` na regressão logística) e importância por permutação.
8. **Mapa.** Índice relativo (saída do modelo, 0 a 1) em cinco classes por quintis, calculados na área de relevo não plano. O relevo plano (declividade média abaixo de 1,5°, definido pelo percentil 5 das presenças; 26,9% da área mapeada) aparece em cinza apenas na exibição. A árvore de decisão foi avaliada, mas não mapeada, porque seu índice tem poucos valores distintos e os quintis não formam classes equilibradas.
9. **WebGIS.** O visitante escolhe o algoritmo (regressão logística, Random Forest ou XGBoost) e liga ou desliga a altitude e a geologia (12 combinações), com a camada de contexto dos setores de risco de Jaboatão (SGB).

## Resultados

AUC-ROC no conjunto de teste (20% dos blocos espaciais de 2 km, nunca vistos no treino; baseline com AUC de 0,500):

| Versão | Regressão logística | Árvore de decisão | Random Forest | XGBoost |
|:--|--:|--:|--:|--:|
| Terreno | 0,613 | 0,651 | 0,682 | 0,679 |
| Terreno + geologia | 0,811 | 0,802 | 0,817 | 0,819 |
| Terreno + altitude | 0,752 | 0,841 | 0,863 | 0,867 |
| Terreno + altitude + geologia | 0,865 | 0,881 | 0,890 | 0,889 |

- **A altitude e a geologia respondem pelo desempenho, e o algoritmo importa menos.** Só com terreno, os quatro algoritmos ficam entre 0,613 e 0,682; com altitude e geologia, entre 0,865 e 0,890. Random Forest e XGBoost ficam empatados (diferença de até 0,004, dentro do ruído de um teste com 725 pontos).
- **A geologia melhora todos os algoritmos.** Na ablação com validação cruzada espacial (só no treino), o ganho de AUC é de 0,07 a 0,09 sem altitude e de 0,007 a 0,015 com altitude nos algoritmos de árvores (0,069 na regressão logística). Com a altitude e sem a geologia, a regressão logística fica em 0,752, porque o efeito da altitude não é monotônico.
- No teste, os ganhos da geologia são maiores do que na validação cruzada; como o teste reúne cerca de 28 blocos, a validação cruzada é a evidência principal.
- **SHAP (XGBoost).** Com altitude, ela domina com folga. Sem altitude, a declividade e a curvatura lideram só com terreno; com geologia, a Formação Barreiras e os gnaisses passam a pesar quase tanto quanto a declividade.
- AUC no teste por município e demais métricas das 16 combinações estão no relatório.
- A janela de extração e a comparação com e sem altitude foram decididas olhando também o desempenho no teste; a inclusão da geologia foi decidida só no treino.

Validação externa com 178 setores de risco do SGB em Jaboatão: razão de concentração dos setores nas classes alta e muito alta, em relação à área não plana do município (1,0 = o mapa não distingue os setores do restante):

| Versão | Regressão logística | Random Forest | XGBoost |
|:--|--:|--:|--:|
| Terreno | 0,49 | 1,09 | 1,13 |
| Terreno + geologia | 0,82 | 1,37 | 1,38 |
| Terreno + altitude | 1,43 | 2,04 | 1,98 |
| Terreno + altitude + geologia | 1,98 | 2,45 | 2,32 |

A ordem das versões é a mesma do AUC no teste no Random Forest e no XGBoost. A distribuição dos registros por classe e as demais tabelas estão no relatório (`docs/`).

## Limitações

Os mapas representam suscetibilidade e não substituem avaliações geotécnicas locais ou sistemas de alerta.

- **Fatores.** Terreno e geologia em escala 1:100.000 (contatos com incerteza de dezenas de metros); sem uso e cobertura da terra, vegetação nem chuva. A altitude e a geologia podem refletir, em parte, a ocupação e a densidade de registros.
- **Registros e ausências.** Os registros se concentram onde há ocupação e atendimento a ocorrências; as ausências são presumidas e podem incluir deslizamentos não registrados. Áreas sem registros, como a zona rural, não foram validadas.
- **Posição e escala.** Os registros têm incerteza de posição (atenuada pela janela de 45 m), o MDT foi reamostrado de 1 m para 5 m e o PE3D é de 2014 a 2016.
- **Avaliação.** Um único conjunto de teste (725 pontos, cerca de 28 blocos), sem intervalos de confiança, usado nas 16 combinações; a validação externa cobre apenas Jaboatão e não é totalmente independente do inventário; não houve validação temporal.
- **Algoritmos.** Quatro algoritmos comparados; KNN, SVM e *gradient boosting* do curso não foram avaliados; a árvore de decisão não foi mapeada.
- **Índice.** Não é uma probabilidade calibrada; as classes são quintis, ou seja, posições relativas, não níveis absolutos de perigo.
- **Cobertura.** Apenas Recife e Jaboatão dos Guararapes; a expansão para a RMR depende de novos registros.

## Referências

- Dias, G. P.; Elldorf, B.; Santos, N. T. S. (2019). Setorização de áreas de alto e muito alto risco a movimentos de massa, enchentes e inundações: Jaboatão dos Guararapes, Pernambuco. Recife: CPRM.
- Pfaltzgraff, P. A. dos S. (2007). *Mapa de suscetibilidade a deslizamentos na região metropolitana do Recife*. Tese (Doutorado em Geociências), Universidade Federal de Pernambuco, Recife.
- Pfaltzgraff, P. A. dos S.; Torres, F. S. de M. (org.) (2020). *Geodiversidade da região metropolitana de Recife, escala 1:100.000*. Recife: CPRM (Serviço Geológico do Brasil).
- Torres, F. S. de M.; Pfaltzgraff, P. A. dos S. (2024). Construção de mapas de suscetibilidade a deslizamentos com uso de dados de acesso livre: Região Metropolitana do Recife (PE). *Geotecnia*, 160, 25-36. doi:10.14195/2184-8394_160_2
- Reichenbach, P. et al. (2018). A review of statistically-based landslide susceptibility models. *Earth-Science Reviews*, 180, 60-91. doi:10.1016/j.earscirev.2018.03.001
- Merghadi, A. et al. (2020). Machine learning methods for landslide susceptibility studies: a comparative overview of algorithm performance. *Earth-Science Reviews*, 207, 103225. doi:10.1016/j.earscirev.2020.103225
- Zhang, J. et al. (2023). Insights into geospatial heterogeneity of landslide susceptibility based on the SHAP-XGBoost model. *Journal of Environmental Management*, 332, 117357. doi:10.1016/j.jenvman.2023.117357
- Roberts, D. R. et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography*, 40, 913-929.
- Lundberg, S. M.; Lee, S.-I. (2017). A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems*, 30.
- Material do curso: ebook do Future Tech Leaders Brasil (<https://ftl-brazil-2026.github.io/ebook/>).

# Radar FIPE: preço nominal vs. real de carros usados (2020-2026)

**[Abrir o dashboard interativo →](https://victorchantre08.github.io/fipe-analise-preditiva/dashboard/)**

Este projeto usa a base pública da Tabela FIPE (via Mobiauto, [Kaggle:
fipe-ficha-tecnica-veiculos](https://www.kaggle.com/datasets/caiquedourado/fipe-ficha-tecnica-veiculos))
para investigar como o preço de carros usados no Brasil se comportou entre
2020 e 2026.

O objetivo não é só o dashboard — é demonstrar como um profissional de
dados hoje transita entre **engenharia, ciência e análise** dentro da
mesma investigação, em vez de ficar restrito a uma única função. O
histórico de commits deste repositório segue a ordem real em que o
trabalho foi feito, incluindo a correção de um erro de interpretação no
meio do caminho — ver [`docs/linha-do-tempo.md`](docs/linha-do-tempo.md).

## O achado central

O carro usado **não valorizou de verdade** durante a crise de
semicondutores (2020-2023): a alta nominal de 22,8% foi quase inteiramente
absorvida pela inflação do período (23,1% de IPCA acumulado), deixando uma
variação **real** de apenas -0,2% — essencialmente zero.

O movimento real e significativo aconteceu depois: entre 2023 e 2026, o
carro usado perdeu em média **18,8% de valor real**, com **86% dos carros
pareados** registrando perda. Essa conclusão só emergiu depois de
questionar a leitura nominal inicial e buscar uma fonte de dado externa à
base original — o IPCA não estava na Tabela FIPE.

| Janela | Variação nominal | Inflação (IPCA) | Variação real |
| --- | --- | --- | --- |
| 2020 → 2023 | +22,8% | +23,1% | **-0,2%** |
| 2023 → 2026 | -4,6% | +17,4% | **-18,8%** |

## As três competências neste projeto

| Competência | O que entregou aqui | Pasta |
| --- | --- | --- |
| **Engenharia de dados** | Ingestão de 8 fontes brutas, modelagem por chave, decisão de pareamento (`codigo_fipe` + `ano_modelo`), pipeline reproduzível | [`engenharia/`](engenharia/) |
| **Ciência de dados** | Teste de hipótese (bolha vs. idade), reconhecimento de variável omitida, enriquecimento com dado externo (IPCA), cálculo de inflação exata | [`ciencia/`](ciencia/) |
| **Análise de dados** | Agregação final, dashboard interativo, tradução do achado científico em decisão | [`analise/`](analise/) |

## Como rodar

```bash
pip install -r requirements.txt

# coloque os 8 arquivos .parquet brutos (precos, modelos, marcas, fichas,
# ficha_caracteristicas, ficha_titulos, veiculo_produto_parte_1/2) em ./dados_brutos/
python engenharia/01_ingestao_limpeza.py
python engenharia/02_pareamento_temporal.py
python ciencia/03_curva_depreciacao_idade.py
python ciencia/04_ipca_deflacao.py
python analise/05_agregacao_dashboard.py
```

Cada script lê a saída do anterior em `./dados_processados/` — rode nessa ordem.

## Documentação completa

- [`docs/linha-do-tempo.md`](docs/linha-do-tempo.md) — o histórico completo da investigação, em estilo de log de commits: o que concluímos com o dado cru, o que pareceu estranho, e o que fomos buscar fora da base para responder.
- [`docs/pipeline-de-dados.md`](docs/pipeline-de-dados.md) — dicionário de dados, decisões de modelagem e limitações conhecidas.
- [`docs/reversao-2020-2023.md`](docs/reversao-2020-2023.md) — a análise detalhada da reversão de preço, nominal vs. real.

## Limitações conhecidas

- A curva de depreciação por idade entre os três cortes temporais é uma comparação exploratória de medianas, sem controle de composição de modelos nem regressão formal.
- O IPCA mensal usado foi coletado de agregação pública de terceiros, não direto do IBGE/SIDRA — os valores batem com o que o IBGE divulgou, mas a fonte primária oficial é o próximo passo de validação.
- A base tem um gap temporal: série contínua jan/2020–fev/2023, depois um único corte em out/2026.

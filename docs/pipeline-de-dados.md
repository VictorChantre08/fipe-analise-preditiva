# Pipeline de dados: da base bruta ao dataset analítico

## As 8 fontes brutas

| Arquivo | Linhas | O que contém | Chave |
| --- | --- | --- | --- |
| `precos` | 1,65M | Valor FIPE mensal por código FIPE + ano-modelo, jan/2020–fev/2023 e out/2026 | `codigo_fipe`, `codigo_modelo` |
| `modelos` | 11.948 | Catálogo de modelos (carro/moto/caminhão) | `codigo_modelo`, `codigo_marca` |
| `marcas` | 245 | Catálogo de marcas | `codigo_marca` |
| `fichas` | 37.794 | Ficha técnica por versão (motor, dimensões, itens de série) | `id_versao`, `codigo_fipe` |
| `ficha_caracteristicas` | 2,70M | Versão chave-valor da mesma ficha técnica | `id_versao` |
| `ficha_titulos` | 87 | Metadados de rótulos/FAQ da ficha | — |
| `veiculo_produto_parte_1/2` | 25,46M (soma) | Tabela de correspondência entre nomes de modelo e agrupamentos | `codigo_modelo` |

As tabelas se conectam por chaves numéricas, nunca por nome de texto — isso
evita erro de correspondência por grafia diferente do mesmo modelo.

## Decisões de engenharia e por quê

**Filtrar só carros.** A ficha técnica só cobre bem carros e motos (31.650
de 37.794 fichas são carro). Carro também é o maior volume em `precos`.

**Parear por `codigo_fipe` + `ano_modelo`, nunca por marca ou modelo
solto.** Comparar "a marca X em 2020" com "a marca X em 2023" misturaria
carros diferentes (modelos descontinuados, lançados, linhas trocadas).
Parear pela combinação exata garante que estamos acompanhando o mesmo
carro específico envelhecendo.

**Excluir `zero_km` da análise de depreciação.** Misturar 0km com usado
quebraria a lógica de "preço por idade".

**Nulos tratados por exclusão pontual, nunca por imputação.** Um valor
imputado em `ano_modelo` erraria sistematicamente a idade do carro.

**`veiculo_produto_parte_1/2` não entrou na análise principal.** Tabela de
correspondência de nomes (25M linhas), fora do escopo das perguntas
respondidas aqui.

## O fluxo, do bruto ao analítico

1. Ingestão dos 8 arquivos parquet.
2. Filtro: `modelos` e `precos` restritos a `tipo_veiculo == 'carro'`.
3. Join: `precos` + `modelos` + `marcas` por chave numérica.
4. Limpeza: remoção de nulos em `ano_modelo`.
5. Pareamento temporal: mesmo carro nos três cortes (2020/2023/2026).
6. Enriquecimento externo: fichas técnicas (opcionais) + IPCA mensal.
7. Saída: dataset agregado para o dashboard.

## Limitações conhecidas

- **Gap temporal da fonte**: série contínua jan/2020–fev/2023, depois só
  out/2026.
- **Composição pode mudar entre cortes**: não controlamos se o mix de
  modelos disponíveis é o mesmo em cada corte ao comparar curvas de
  depreciação.
- **Inflação por fonte externa**: o IPCA mensal foi coletado de agregação
  de terceiros, não direto do IBGE/SIDRA — os valores batem com o
  divulgado publicamente, mas a fonte primária oficial é o próximo passo
  de validação.

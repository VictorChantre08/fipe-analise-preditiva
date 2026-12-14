# Linha do tempo: do dado bruto à decisão

Este não é o relatório final — é o histórico real da investigação,
registrado como um log de commits. Cada etapa mostra o que concluímos com
o dado que tínhamos na mão, o que pareceu estranho ou incompleto, e o que
fomos buscar fora da base para responder. O objetivo é expor o raciocínio,
não só o resultado.

1. **[engenharia] Ingestão e modelagem.** 8 tabelas parquet (preços,
   modelos, marcas, fichas técnicas, características, títulos, matching de
   produto) relacionadas por chaves (`codigo_fipe`, `codigo_modelo`,
   `id_versao`). Filtramos para carros, tratamos nulos, e decidimos parear
   por `codigo_fipe` + `ano_modelo` para acompanhar o mesmo carro
   específico ao longo do tempo — essa decisão de modelagem sustenta toda
   a análise que vem depois.

2. **[análise] Primeira leitura do dado cru.** O KPI mostrou +26,3% de
   "valorização" nominal entre jan/2020 e fev/2023, com quase todas as 110
   marcas subindo juntas. Uma leitura ingênua diria: "o usado valorizou,
   compre estoque agora".

3. **[ciência] Primeiro alerta.** Carro não valoriza por padrão — ele
   deprecia. Uma alta generalizada e simultânea em quase toda marca é
   sintoma de evento macro, não de qualidade de produto. Hipótese inicial,
   ainda genérica: crise de oferta (semicondutores).

4. **[ciência] Construção da ponte temporal.** Identificamos um gap na
   base (dados contínuos até fev/2023, depois um único corte em out/2026)
   e pareamos os mesmos carros nos três pontos. Resultado: +22,8% nominal
   (2020→2023) seguido de -4,6% nominal (2023→2026) — a alta reverteu
   parcialmente. A hipótese de bolha ganhou evidência direta.

5. **[ciência] Tentativa de decompor a causa.** Comparamos a curva de
   depreciação por idade nos três cortes para separar "reversão de bolha"
   de "depreciação natural reassumindo". Resultado ambíguo: a curva mudou
   de formato nas idades médias (6-12 anos), não é uma resposta limpa.
   Reconhecemos o limite: é uma análise exploratória de médias, sem
   controle de composição nem regressão formal.

6. **[pergunta crítica] "E se a causa não estiver nos dados que temos?"**
   A base FIPE/Mobiauto registra preço, não causa. Qualquer explicação
   construída só com ela corre o risco de ser incompleta — tecnicamente,
   isso é um problema de **variável omitida**. Decisão: sair da fonte
   primária e buscar enriquecimento externo.

7. **[engenharia + ciência] Busca e validação de fontes externas.**
   Encontramos: colapso de produção de -99% na pandemia (abr/2020, bem no
   início da série); crise de semicondutores tirando ~620 mil carros da
   produção em 2021-2022 (Anfavea); o programa "Carro Popular" (jun/2023),
   que derrubou usados populares em 5,13% em 1 mês segundo a própria
   Mobiauto — a mesma empresa por trás da nossa base; e a reforma
   tributária, que em 2026 ainda está em fase de teste sem cobrança real
   (o imposto seletivo maior para veículos só começa em 2027, então não
   explica o que já vimos).

8. **[ciência] O achado que revisou a conclusão.** Calculamos a inflação
   acumulada (IPCA, mês a mês) nas duas janelas: 23,1% em 2020-2023 contra
   uma valorização nominal observada de 22,8% — quase a mesma coisa. Em
   2023-2026, 17,4% de inflação contra -4,6% nominal, resultando numa
   **queda real de 18,8%**.

9. **[análise] A virada de interpretação.** O carro usado não valorizou de
   verdade durante a pandemia — ele só acompanhou a inflação. O que é real
   e significativo é a perda de valor real depois de 2023. A conclusão
   final é quase oposta à leitura ingênua da etapa 2.

## O que essa jornada demonstra

As três competências não aparecem em fases separadas — elas se revezam
dentro da mesma investigação:

- **Engenharia de dados** sustentou cada etapa: sem o pareamento correto
  na etapa 1, a ponte temporal da etapa 4 teria comparado carros
  diferentes como se fossem o mesmo.
- **Ciência de dados** foi quem questionou a própria conclusão da análise
  (etapas 3, 5, 8) em vez de aceitar o primeiro número bonito.
- **Análise de dados** traduziu cada resultado em linguagem de decisão —
  e foi também quem, na etapa 6, fez a pergunta mais importante do
  projeto: será que o dado que temos é suficiente?

A conclusão final só existe porque o processo permitiu errar a leitura
inicial (etapa 2) e corrigir com evidência (etapa 8).

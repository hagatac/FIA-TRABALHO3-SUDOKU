# Análise Crítica — Trabalho 3

**Equipe:** Adrya Vieira, Hágata Rodrigues, Luís Abdalla, Rafaelly dos Anjos
**Repositório:** https://github.com/hagatac/FIA-TRABALHO3-SUDOKU/tree/main

## 1. Contexto e abordagens

*Por Luís Abdalla.*

O Sudoku é um problema de **raciocínio**, não de busca cega: as regras R1–R5 restringem
o espaço de 4^16 tabuleiros possíveis e resolver é encontrar um *modelo* da base de
conhecimento. As três abordagens fazem isso de formas diferentes. O **LTN** relaxa as 64
variáveis para graus de verdade em [0,1] e *deriva*: minimiza `1 − SatAgg(R1..R4)` por
gradiente e lê a resposta com argmax. O **LBM** transforma cada cláusula em uma penalidade
`φᵢ(x)` e define a energia `E(x) = λ·Σφᵢ(x)`; resolve *amostrando* estados de baixa energia
por simulated annealing (Metropolis-Hastings). O **MaxSAT** raciocina *sobre a KB*: quando o
solver deixa cláusulas violadas, uma heurística (degree, random ou greedy) escolhe pistas a
relaxar e o solver é chamado de novo.

O LBM é chamado de **generativo** porque `p(x) ∝ exp(−E(x))` é uma distribuição sobre
configurações *completas* do tabuleiro, concentrada nos modelos da KB. Amostrar dela *produz*
tabuleiros: não há entrada a classificar, só uma distribuição da qual sortear. Partindo do
tabuleiro vazio, 200 sementes geraram 200 Sudokus válidos, 148 deles distintos (cerca de 0,1 s cada).

## 2. Resultados

> **§2.1–2.3 e §3.1 (perguntas 1–4) — por Hágata Rodrigues.** Números vêm de
> `docs/resultados_auto.md` (gerado por `python -m sudoku.analysis` sobre o
> `results.csv` final; 30 tabuleiros × 3 sementes). "Resolvido" = grade
> completa que satisfaz R1–R4; as pistas são soft (ver README).
> Benchmark: 10 easy (7–8 pistas), 10 medium (5–6), 10 hard (4), exceto os 6
> exemplos do professor. Dois deles (medium nº 1 e hard nº 1) não têm solução
> e um hard tem duas; só os métodos com MaxSAT podem resolver os
> insatisfatíveis, o que deve ser lembrado ao ler as taxas.

### 2.1 Tabuleiros fáceis (10)

| Método | Resolvidos | Tempo (s) | Violações residuais |
|---|---|---|---|
| LTN | 30/30 | 2.36 | 0.00 |
| LBM | 30/30 | 0.08 | 0.00 |
| LTN + MaxSAT(degree) | 30/30 | 1.47 | 0.00 |
| LBM + MaxSAT(degree) | 30/30 | 0.09 | 0.00 |

### 2.2 Tabuleiros médios (10)

| Método | Resolvidos | Tempo (s) | Violações residuais |
|---|---|---|---|
| LTN | 25/30 | 9.50 | 2.07 |
| LBM | 27/30 | 0.51 | 1.30 |
| LTN + MaxSAT(degree) | 27/30 | 15.28 | 1.20 |
| LBM + MaxSAT(degree) | 30/30 | 0.47 | 0.00 |

### 2.3 Tabuleiros difíceis (10)

| Método | Resolvidos | Tempo (s) | Violações residuais |
|---|---|---|---|
| LTN | 23/30 | 13.29 | 3.00 |
| LBM | 27/30 | 1.01 | 0.97 |
| LTN + MaxSAT(degree) | 25/30 | 17.41 | 2.00 |
| LBM + MaxSAT(degree) | 30/30 | 0.97 | 0.00 |

*Como ler (por Hágata Rodrigues).* "Resolvidos" é x/n, com n = tabuleiros × 3 sementes (n=30 por
dificuldade em todos os métodos). A tabela inclui os dois tabuleiros sem solução (#10 médio e #20
difícil), que os métodos puros nunca resolvem porque preservam as pistas; por isso o teto deles é
90% nos médios e nos difíceis. Com MaxSAT o LBM chega a 100% (90/90): só os 6 casos sem solução
precisaram de reparo, e bastou 1 reparo (1 pista relaxada) em cada. O LTN+MaxSAT chega a
82/90 (30/30, 27/30 e 25/30 em fáceis, médios e difíceis): em 12 execuções (#10, #12, #20 e #29
nas 3 sementes, e #21 na semente 1) houve reparo, e em todas o laço relaxou **todas** as pistas
(4 a 6 reparos, o número de pistas do tabuleiro), levando em média ~75 s. Só as 4 da semente 0
terminaram com grade válida; nas sementes 1 e 2 as 8 execuções acabaram com 12 violações. A causa é
que, sem nenhuma pista, o LTN parte do tabuleiro vazio e só converge com a semente 0 (216
iterações; com as sementes 1 e 2 fica nas 2000 iterações, com 12 violações). Ou seja, quando o
gradiente não resolve, o reparo do LTN acaba virando "resolver o Sudoku vazio", que ele faz mal.
Mesmo quando "resolve" (semente 0), as pistas relaxadas mudam o problema (`clues_changed` médio 3,5
nesses casos). As três heurísticas (degree, random, greedy) deram exatamente o mesmo número de
reparos e o mesmo resultado nos 90 pares do LTN e nos 90 do LBM, porque o ranking só decide
*qual* pista soltar primeiro e, nestes tabuleiros de 4 a 6 pistas, o laço acaba soltando todas.
Os tempos são desta rodada (CPU de 1 núcleo) e variam por máquina; contagens de resolvidos e de
violações são reprodutíveis com as mesmas sementes. As tabelas por heurística (§2.4) estão em
`docs/resultados_auto.md` e em `python -m scripts.maxsat_table results.csv`.

### 2.4 Heurísticas do MaxSAT

*Por Rafaelly dos Anjos.*

O laço de reparo (`maxsat_repair.repair`) chama o solver (LTN ou LBM), conta as violações de R1–R4 no tabuleiro devolvido e, se houver alguma, utiliza uma heurística para escolher qual pista será relaxada. Foram avaliadas três estratégias: degree, random e greedy.

A heurística **degree** seleciona a célula que aparece no maior número de cláusulas violadas. A **random** escolhe aleatoriamente uma das células envolvidas nas violações, enquanto a **greedy** testa os possíveis valores para cada célula candidata e seleciona aquela que resulta no menor número de violações.

Os resultados das 720 execuções, considerando 30 tabuleiros, três sementes e os diferentes métodos, estão apresentados na tabela:

| Solver | Heurística | Execuções resolvidas | Reparos médios | Tempo médio (s) |
|---|---|---:|---:|---:|
| LTN | Degree | 82/90 | 0,578 | 11,387 |
| LTN | Random | 82/90 | 0,578 | 11,204 |
| LTN | Greedy | 82/90 | 0,578 | 11,101 |
| LBM | Degree | 90/90 | 0,067 | 0,509 |
| LBM | Random | 90/90 | 0,067 | 0,505 |
| LBM | Greedy | 90/90 | 0,067 | 0,500 |

Os resultados mostram que as três heurísticas apresentaram o mesmo número de reparos e a mesma taxa de resolução para cada solver. A estratégia greedy apresentou os menores tempos médios, embora a diferença em relação às demais tenha sido pequena.

Também é possível observar que o LBM precisou de menos reparos e apresentou tempos menores que o LTN. Isso acontece porque o LBM conseguiu resolver a maioria dos tabuleiros antes de precisar acionar o mecanismo de reparo, enquanto o LTN apresentou mais dificuldades em alguns casos.

É importante destacar que os tempos apresentados consideram todas as execuções, inclusive aquelas em que nenhum reparo foi necessário. Os valores podem variar conforme o ambiente de execução.

## 3. Discussão

### 3.1 Comparação direta LTN × LBM

Para cada tabuleiro do benchmark, compare as soluções produzidas pelos
dois métodos. Responda:

1. **Solução idêntica?** Para cada tabuleiro, LTN e LBM chegaram ao
   *mesmo* tabuleiro final? Se não, quantas células diferem?
2. **Qual chegou primeiro?** Em média, qual método convergiu em menos
   tempo? Isso muda com a dificuldade?
3. **Estabilidade:** rodando 3 vezes com sementes diferentes, as
   soluções do LTN variam? E as do LBM?
4. **Qualidade:** quando ambos resolvem, as soluções são igualmente
   válidas? Quando um falha, o outro também falha no mesmo tabuleiro?
5. **Padrão de erro:** quando LTN falha, ele tende a violar quais
   regras (R1, R2, R3 ou R4)? E o LBM?

1. *Solução idêntica?* (por Hágata Rodrigues) — Sim, sempre que os dois resolveram: nos 78
   pares (tabuleiro × semente) em que LTN e LBM chegaram a uma grade válida, os tabuleiros finais
   são exatamente iguais (0 células diferentes). Isso é esperado, pois 27 dos 30 tabuleiros têm
   solução única. Os 12 pares restantes diferem em 1 a 11 células, e em todos pelo menos um dos
   métodos falhou: em #12 e #29 o LTN parou 1 célula fora da solução que o LBM achou; em #21 (duas
   soluções) a semente 1 difere em 11 células, porque o LTN falhou e o LBM caiu na outra
   solução; em #10 e #20 (sem solução) os dois terminam em estados inválidos diferentes (4 a 7
   células). Média de células diferentes por par: 0,00 nos fáceis, 0,63 nos médios e 1,07 nos
   difíceis (tabela completa em `resultados_auto.md`, seção 2). No #21, quando os dois resolveram
   com a mesma semente, chegaram à mesma das duas soluções (semente 0 → uma, semente 2 → a outra).
2. *Qual chegou primeiro?* (por Hágata Rodrigues) — O LBM, em 89 dos 90 pares. Tempo médio
   LTN × LBM: 2,36 s × 0,08 s nos fáceis, 9,50 s × 0,51 s nos médios e 13,29 s × 1,01 s nos
   difíceis (8,39 s × 0,53 s no total, cerca de 16 vezes). A ordem não muda com a dificuldade; a
   vantagem do LBM diminui um pouco (razão LBM/LTN de 0,035 nos fáceis para 0,076 nos difíceis).
   A média do LTN é puxada para cima pelas falhas, que gastam as 2000 iterações (cerca de 45 s
   nesta máquina, contra 2,7 s quando resolve); nas execuções que resolvem, o LBM gasta 0,3 s e
   o LTN 2,7 s, cerca de 9 vezes. Os tempos absolutos variam entre máquinas (ver nota após §2.3).
3. *Estabilidade?* (por Hágata Rodrigues) — Nos tabuleiros de solução única que resolvem, os dois
   dão o mesmo final em todas as sementes. O resultado do LTN varia em 4 dos 30 tabuleiros (#10,
   #12, #20, #21) e o do LBM em 3 (#10, #20, #21). No LTN a semente só muda o ruído inicial
   (desvio 1e-4), então a variação é "converge ou não": #12 falha em 2 de 3 sementes, #21 em 1 e
   #29 falha nas 3, sempre com 6 violações (mínimo local determinístico). Por isso a variância do
   tempo do LTN é grande nos médios e difíceis (43,2 e 43,7 s², média entre tabuleiros), contra
   0,47 s² nos fáceis. No LBM, a variância do tempo é pequena (0,03, 0,06 e 0,85 s²) e o final só
   muda nos tabuleiros #10 e #20 (sem solução, em que as violações residuais oscilam, por exemplo
   25, 8 e 6 no #10) e no #21, cujas duas soluções são sorteadas. Variância das violações
   residuais (média por dificuldade): LTN 0,00 / 5,16 / 0,80; LBM 0,00 / 7,27 / 6,42, em fáceis /
   médios / difíceis; no LBM ela vem só dos dois tabuleiros sem solução.
4. *Qualidade?* (por Hágata Rodrigues) — Matriz de concordância (90 pares): ambos resolveram 78;
   só o LTN resolveu 0; só o LBM resolveu 6; ambos falharam 6 (concordância 84/90 = 93%). Quando
   ambos resolvem, as soluções são igualmente válidas (0 violações em R1–R4) e idênticas. Quando um
   falha, o outro nem sempre falha: as falhas do LBM (#10 e #20, sem solução) são um subconjunto
   das do LTN, que também falha em #12, #21 e #29, tabuleiros que têm solução e o LBM resolve. Nunca
   ocorreu o inverso.

5. *Padrão de erro?* — **LBM (por Luís Abdalla).** Das 90 execuções, o LBM falhou em 6, todas nos
   dois tabuleiros sem solução (#10 e #20) × 3 sementes. Nessas falhas as violações se
   distribuem entre as regras: R1 20,6%, R2 23,5%, R3 35,3% e R4 20,6% (seção 6 de
   `resultados_auto.md`). O LBM **pode violar R1**, isto é, deixar uma célula sem valor,
   porque a energia soma todas as cláusulas com o mesmo peso e o estado de menor energia de
   um problema inconsistente não é necessariamente uma grade completa. 

   **LTN (por Adrya Vieira).** Das 90 execuções, o LTN falhou em 12: 6 nos dois tabuleiros sem
   solução (#10 e #20) e 6 em tabuleiros que têm solução (#12, #21 e #29). Nas falhas, as
   violações foram R1 = 0%, R2 = 34,2%, R3 = 30,3% e R4 = 35,5%, ou seja, ficaram divididas de
   forma parecida entre linhas, colunas e blocos. O LTN não viola R1 porque o argmax sempre
   escolhe um número para cada célula; o erro aparece quando duas células escolhem o mesmo
   número. Isso mostra a natureza do mecanismo: o gradiente trabalha com valores *contínuos* e
   melhora a satisfação média das regras, mas uma média alta não garante que o tabuleiro lido no
   final respeite todas elas. Já o LBM trabalha com estados *discretos* e conta cada cláusula
   violada.


### 3.2 Discussão geral
6. *Quando o LTN foi melhor? Por quê?* (por Adrya Vieira) — Neste benchmark, o LTN não foi
   melhor que o LBM em taxa de solução: não houve nenhum par (tabuleiro, semente) em que só o
   LTN resolvesse, e ele foi mais rápido em apenas 1 dos 90 pares. O ponto forte dele aparece
   nos tabuleiros fáceis, em que empata com o LBM (30 de 30) com tempo médio de
   2,36 s, contra 0,08 s do LBM. Com 7 ou 8 pistas, a informação se propaga bem pelo gradiente e há pouca
   ambiguidade. O LTN também sempre devolve uma grade completa, porque o argmax preenche todas
   as células, mas isso não significa que a grade esteja certa.

7. *Quando o LBM foi melhor?* (por Luís Abdalla) — Nos tabuleiros médios e difíceis. Resolveu 100% dos tabuleiros
   que têm solução (os únicos 6 fracassos são os dois tabuleiros inconsistentes), contra 78 de 90
   do LTN no total, e foi em média cerca de 16 vezes mais rápido (0,53 s contra 8,39 s no `results.csv`; os tempos absolutos variam entre máquinas, mas a ordem de grandeza se mantém). A
   diferença na taxa de solução cresce com a dificuldade: o LTN resolve 100% dos fáceis, 83% dos
   médios e 77% dos difíceis, enquanto o LBM fica em 100%, 90% e 90% (o restante são os
   insatisfatíveis). A razão é que o SA aceita pioras ocasionais e consegue sair de mínimos
   locais, ao passo que o gradiente do LTN pode ficar preso em soluções fuzzy "quase boas" cujo
   argmax viola R2–R4. Na concordância, quando os dois resolveram (78 pares), chegaram sempre ao
   mesmo tabuleiro.

8. *Qual foi a melhor heurística?* (por Rafaelly dos Anjos) — A heurística greedy apresentou os menores tempos médios de execução, tanto com o   
   LTN quanto com o LBM. Entretanto, a diferença foi pequena em relação às heurísticas degree e random. As três estratégias apresentaram a mesma quantidade média de reparos e a mesma taxa de resolução em todos os testes. Isso ocorreu porque, nos tabuleiros avaliados, a escolha da ordem das pistas a serem relaxadas não alterou significativamente o resultado final. Portanto, não houve uma heurística claramente superior em termos de eficácia. A greedy teve uma pequena vantagem no tempo de execução, mas a degree e a random também demonstraram resultados equivalentes. 

9. *Quem se beneficia mais do MaxSAT?* (por Rafaelly dos Anjos) — O LBM apresentou o maior benefício com a utilização do MaxSAT. Sem o mecanismo 
   de reparo, o LBM resolveu 84 das 90 execuções, enquanto com MaxSAT chegou a 90 resoluções. Já o LTN passou de 78 para 82 resoluções. Observando as dificuldades, o LBM passou de 90% para 100% de resolução nos tabuleiros médios e difíceis, enquanto o LTN apresentou uma melhoria de 83,3% para 90% nos médios e de 76,7% para 83,3% nos difíceis. Isso demonstra que o MaxSAT contribuiu para melhorar os resultados dos dois métodos, mas teve um impacto maior no LBM. Entretanto, é importante considerar que os tabuleiros sem solução exigiram o relaxamento de pistas originais, ou seja, o mecanismo conseguiu produzir uma grade válida, mas modificando o problema inicial.     

10. *O LBM gerou soluções a partir do vazio?* (por Luís Abdalla) — Sim. Com o tabuleiro vazio (nenhuma pista), 200
    sementes chegaram a energia zero, em cerca de 0,1 s em média, produzindo **148 grades distintas**
    das 288 que existem. Isso ilustra o caráter generativo: o modelo não memoriza uma resposta,
    ele define uma distribuição cuja massa está nos modelos da KB e a semente escolhe qual
    sortear. O mesmo efeito aparece no tabuleiro #21, que tem duas soluções: sementes diferentes
    chegam a soluções diferentes, ambas válidas.

11. *Limitações* — **LBM (Luís Abdalla):** é estocástico, então não há garantia de achar a solução,
    só probabilidade controlada por número de passos e reinícios. É sensível à razão λ/T: com
    os valores sugeridos no template (λ=10, T de 5 a 0,05) o sucesso foi de ~41% na
    calibração (`python -m scripts.calibrate_lbm`: 7 tabuleiros, os 6 do professor mais o vazio; o
    máximo possível era 71%, pois 2 dos 7 eram impossíveis),
    contra 71% — isto é, 100% dos resolvíveis — com λ=1 e T de 1 a 0,1. Não prova insatisfatibilidade: num
    tabuleiro impossível apenas esgota o orçamento (cerca de 2 s com 3 reinícios) e devolve um
    estado com violações. E escala mal: em 9×9 são 729 variáveis. 
    
    **MaxSAT (por Rafaelly dos Anjos):** o nosso laço é uma heurística de busca local sobre as pistas, não um solver MaxSAT exato: não garante o menor número de pistas relaxadas, coisa que um solver exato obteria minimizando as cláusulas soft violadas. Ele também depende do solver de baixo: cada reparo é uma nova resolução completa (LTN ou LBM), então herda o custo e a aleatoriedade deles. Como as pistas são soft, o laço pode "resolver" alterando pistas, isto é, entregar a resposta de outro puzzle. Nos tabuleiros sem solução isso é inevitável, mas nos que têm solução ele pode descartar pistas corretas, porque as heurísticas olham para onde estão as violações, não para quais pistas estão erradas; por isso reportamos clues_changed junto da taxa de solução. Por fim, o greedy testa 4 valores por candidata sobre todas as cláusulas, o que é barato em 4×4, mas cresce rápido em 9×9.

    **LTN (por Adrya Vieira):** é muito sensível à configuração. Com os operadores e o ruído
    inicial testados primeiro, ele não resolveu nenhum dos 3 tabuleiros da amostra. O principal
    problema estava na inicialização: com um ruído de desvio 0,1 o Adam provavelmente "decide" valores ao acaso
    antes de as pistas se propagarem, por isso o tensor começa quase em zero (desvio 0,0001).
    Mesmo calibrado, pode parar em mínimos locais (tabuleiros #12, #21 e #29) e não prova que um
    tabuleiro é impossível: apenas gasta as 2000 iterações (cerca de 45 s no `results.csv`, contra 2,7 s em média quando resolve). Além disso, a satisfação fuzzy pode ser alta
    mesmo com o tabuleiro final inválido.

## 4. Trace de resolução

Mostre pelo menos 3 casos completos com:
- tabuleiro inicial;
- trace do LTN ou LBM (sat/energia por iteração);
- trace do MaxSAT (violações + células resetadas por iteração);
- solução final e número total de reparos.

### 4.1 Traces do LBM

*Por Luís Abdalla.*

Os traces completos (energia por passo, tabuleiro inicial e solução final) estão em
`docs/traces_lbm.md`, gerados por `python -m scripts.lbm_trace` com a semente 0. Resumo:

- **Caso 1 — tabuleiro #22 (difícil, 4 pistas): o reinício salva a busca.** A energia cai de 33
  para 4 violações em cerca de 6 000 passos e o 1º reinício fica preso aí até o passo 20 000
  (mínimo local). O 2º reinício parte de outro ruído e chega à energia 0 no passo 6 213.
- **Caso 2 — tabuleiro #21 (duas soluções): amostragem.** A semente 0 resolve no passo 1 580 e a
  semente 1 no passo 1 999, com soluções válidas que diferem em 12 células. O LBM sorteia entre
  os modelos da KB.
- **Caso 3 — tabuleiro #10 (sem solução), LBM + MaxSAT (degree).** O LBM sozinho termina com 6
  violações depois de esgotar os 3 reinícios (cerca de 2 s). No laço de reparo, a iteração 0 mede
  25 violações no tabuleiro decodificado e reseta a pista da célula (2,1). Na iteração 1 há 0
  violações, com 1 reparo.

Os traces do LTN estão em `docs/trace_ltn.md` e os do MaxSAT, na seção 4.2.

### 4.2 Traces do MaxSAT

*Por Rafaelly dos Anjos.*

Os traces do MaxSAT foram gerados com três casos do benchmark, utilizando as heurísticas degree, random e greedy. Em cada execução, foram registrados o número de violações, as células selecionadas para reset e a quantidade total de reparos.

- **Caso 1 — Tabuleiro #10 (médio, sem solução):** utilizando o LBM, as três heurísticas conseguiram resolver o tabuleiro após apenas 1 reparo. A heurística degree selecionou a célula (2,1), random selecionou (4,3) e greedy selecionou (2,1). Todas chegaram a uma solução válida, eliminando as 25 violações identificadas no início do reparo.

- **Caso 2 — Tabuleiro #20 (difícil, sem solução):** novamente utilizando o LBM, as três heurísticas precisaram de apenas 1 reparo. Degree selecionou (1,4), random selecionou (3,3) e greedy selecionou (1,4). Após a alteração da pista, o tabuleiro passou a apresentar zero violações.

- **Caso 3 — Tabuleiro #12 (médio, com solução):** utilizando o LTN, foram necessários 6 reparos para alcançar uma solução válida. As três heurísticas escolheram as células em ordens diferentes, mas chegaram ao mesmo resultado, com zero violações. Nesse caso, foram alteradas 5 pistas originais.

Os experimentos mostram que o comportamento das heurísticas depende do solver utilizado e do estado inicial do tabuleiro. Enquanto o LBM precisou de apenas um reparo nos dois primeiros casos, o LTN necessitou de mais alterações no terceiro caso. Apesar das diferentes escolhas de células, as três estratégias conseguiram alcançar resultados equivalentes nesses exemplos.

Os traces completos, incluindo as tabelas de cada iteração, as células resetadas e os tabuleiros finais, estão disponíveis em `docs/traces_maxsat.md`.

## 5. Referências consultadas

-  Tran, Mota & d'Avila Garcez (2026). Reasoning in Neurosymbolic AI: Logical Boltzmann Machines.
- Hinton (2002). Training products of experts by minimizing contrastive divergence.
- Kirkpatrick, Gelatt & Vecchi (1983). Optimization by simulated annealing. *Science*, 220.
- Claude (Anthropic) foi usado como assistente para escrever e depurar o `lbm_solver.py` e os scripts de calibração.
- Badreddine et al. (2022). Logic Tensor Networks. *Artificial Intelligence*, 303.
- LTNtorch (biblioteca usada no `ltn_solver.py`).
- Claude (Anthropic) foi usado como assistente para escrever e testar o `ltn_solver.py` e as partes do LTN nesta análise.
- Morris, P. (1993). The Breakout Method. AAAI. (heurística `degree`)
- Dechter, R. (2003). Constraint Processing. Morgan Kaufmann. (heurística `degree`)
- Selman, B., Kautz, H. & Cohen, B. (1994). Noise Strategies for Local Search. AAAI. (heurística `random`)
- Cai, S. & Lei, Z. (2020). Tailored Local Search for SATLike. AAAI. (heurística `greedy`; título conforme a lista do enunciado)
- Orvalho, Alenyà & Manyà (2026). MaxSAT-Based Feedback for Sudoku. arXiv.
- Claude (Anthropic) foi usado como assistente para escrever e testar o `maxsat_repair.py`, o `tests/test_maxsat.py` e os scripts `scripts/maxsat_trace.py` e `scripts/maxsat_table.py`.

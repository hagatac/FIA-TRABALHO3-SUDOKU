# Análise Crítica — Trabalho 3

**Equipe:** Adrya Vieira, Hágata Rodrigues, Luís Abdalla, Rafaelly dos Anjos
**Repositório:** [link]

> Preencha (>= 1200 palavras). Indique quem escreveu qual seção.

## 1. Contexto e abordagens (150 palavras) — por Pessoa 3 (LBM)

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
tabuleiro vazio, 200 sementes geraram 200 Sudokus válidos, 148 deles distintos.

## 2. Resultados (300 palavras + tabelas) — por [nome]

> **§2.1–2.3 e §3.1 (perguntas 1–4) — por [Pessoa 1].** Números vêm de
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
| LTN | | | |
| LBM | | | |
| LTN + MaxSAT(degree) | | | |
| LBM + MaxSAT(degree) | | | |

### 2.2 Tabuleiros médios (10) — idem
### 2.3 Tabuleiros difíceis (10) — idem

### 2.4 Heurísticas do MaxSAT

| Heurística | Nº médio de reparos | Tempo médio (s) |
|---|---|---|
| degree | | |
| random | | |
| greedy | | |

## 3. Discussão (500 palavras) — por [nome]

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

**Respostas (por [Pessoa 1], perguntas 1–4; a 5 é de [Pessoa 2] e [Pessoa 3]):**

5. *Padrão de erro?* — **LBM (por Pessoa 3).** Das 90 execuções, o LBM falhou em 6, todas nos
   dois tabuleiros sem solução (#10 e #20) × 3 sementes. Nessas falhas as violações se
   distribuem entre as regras: R1 20,6%, R2 23,5%, R3 35,3% e R4 20,6% (seção 6 de
   `resultados_auto.md`). O LBM **pode violar R1**, isto é, deixar uma célula sem valor,
   porque a energia soma todas as cláusulas com o mesmo peso e o estado de menor energia de
   um problema inconsistente não é necessariamente uma grade completa. 

   **LTN (por Pessoa 2).** Das 90 execuções, o LTN falhou em 12: 6 nos dois tabuleiros sem
   solução (#10 e #20) e 6 em tabuleiros que têm solução (#12, #21 e #29). Nas falhas, as
   violações foram R1 = 0%, R2 = 34,2%, R3 = 30,3% e R4 = 35,5%, ou seja, ficaram divididas de
   forma parecida entre linhas, colunas e blocos. O LTN não viola R1 porque o argmax sempre
   escolhe um número para cada célula; o erro aparece quando duas células escolhem o mesmo
   número. Isso mostra a natureza do mecanismo: o gradiente trabalha com valores *contínuos* e
   melhora a satisfação média das regras, mas uma média alta não garante que o tabuleiro lido no
   final respeite todas elas. Já o LBM trabalha com estados *discretos* e conta cada cláusula
   violada.


### 3.2 Discussão geral
6. *Quando o LTN foi melhor? Por quê?* (por Pessoa 2) — Neste benchmark, o LTN não foi
   melhor que o LBM em taxa de solução: não houve nenhum par (tabuleiro, semente) em que só o
   LTN resolvesse, e ele foi mais rápido em apenas 1 dos 90 pares. O ponto forte dele aparece
   nos tabuleiros fáceis, em que empata com o LBM (30 de 30) com tempo médio abaixo de
   1 segundo (0,76 s, contra 0,04 s do LBM). Com 7 ou 8 pistas, a informação se propaga bem pelo gradiente e há pouca
   ambiguidade. O LTN também sempre devolve uma grade completa, porque o argmax preenche todas
   as células, mas isso não significa que a grade esteja certa.

7. *Quando o LBM foi melhor?* — Nos tabuleiros médios e difíceis. Resolveu 100% dos tabuleiros
   que têm solução (os únicos 6 fracassos são os dois tabuleiros inconsistentes), contra 78 de 90
   do LTN no total, e foi em média cerca de 12 vezes mais rápido (0,22 s contra 2,56 s). A
   diferença na taxa de solução cresce com a dificuldade: o LTN resolve 100% dos fáceis, 83% dos
   médios e 77% dos difíceis, enquanto o LBM fica em 100%, 90% e 90% (o restante são os
   insatisfatíveis). A razão é que o SA aceita pioras ocasionais e consegue sair de mínimos
   locais, ao passo que o gradiente do LTN pode ficar preso em soluções fuzzy "quase boas" cujo
   argmax viola R2–R4. Na concordância, quando os dois resolveram (78 pares), chegaram sempre ao
   mesmo tabuleiro.

10. *O LBM gerou soluções a partir do vazio?* — Sim. Com o tabuleiro vazio (nenhuma pista), 200
    sementes chegaram a energia zero, em 0,09 s em média, produzindo **148 grades distintas**
    das 288 que existem. Isso ilustra o caráter generativo: o modelo não memoriza uma resposta,
    ele define uma distribuição cuja massa está nos modelos da KB e a semente escolhe qual
    sortear. O mesmo efeito aparece no tabuleiro #21, que tem duas soluções: sementes diferentes
    chegam a soluções diferentes, ambas válidas.

11. *Limitações* — **LBM (Pessoa 3):** é estocástico, então não há garantia de achar a solução,
    só probabilidade controlada por número de passos e reinícios. É sensível à razão λ/T: com
    os valores sugeridos no template (λ=10, T de 5 a 0,05) o sucesso foi de ~41% na
    calibração (o máximo possível era 71%, pois 2 dos 7 tabuleiros testados eram impossíveis),
    contra 71% — isto é, 100% dos resolvíveis — com λ=1 e T de 1 a 0,1. Não prova insatisfatibilidade: num
    tabuleiro impossível apenas esgota o orçamento (~1,5 s com 3 reinícios) e devolve um
    estado com violações. E escala mal: em 9×9 são 729 variáveis. _[Pessoa 4: do MaxSAT]_

    **LTN (por Pessoa 2):** é muito sensível à configuração. Com os operadores e o ruído
    inicial testados primeiro, ele não resolveu nenhum dos 3 tabuleiros da amostra. O principal
    problema estava na inicialização: com um ruído de desvio 0,1 o Adam provavelmente "decide" valores ao acaso
    antes de as pistas se propagarem, por isso o tensor começa quase em zero (desvio 0,0001).
    Mesmo calibrado, pode parar em mínimos locais (tabuleiros #12, #21 e #29) e não prova que um
    tabuleiro é impossível: apenas gasta as 2000 iterações (cerca de 14 s na nossa máquina de
    teste, contra menos de 1 s quando resolve). Além disso, a satisfação fuzzy pode ser alta
    mesmo com o tabuleiro final inválido.    
## 4. Trace de resolução (obrigatório)

Mostre pelo menos 3 casos completos com:
- tabuleiro inicial;
- trace do LTN ou LBM (sat/energia por iteração);
- trace do MaxSAT (violações + células resetadas por iteração);
- solução final e número total de reparos.

## 5. Referências consultadas

-  Tran, Mota & d'Avila Garcez (2026). Reasoning in Neurosymbolic AI: Logical Boltzmann Machines.
- Hinton (2002). Training products of experts by minimizing contrastive divergence.
- Kirkpatrick, Gelatt & Vecchi (1983). Optimization by simulated annealing. *Science*, 220.
- Claude (Anthropic) foi usado como assistente para escrever e depurar o `lbm_solver.py` e os scripts de calibração.
- Badreddine et al. (2022). Logic Tensor Networks. *Artificial Intelligence*, 303.
- LTNtorch (biblioteca usada no `ltn_solver.py`).
- Claude (Anthropic) foi usado como assistente para escrever e testar o `ltn_solver.py` e as partes do LTN nesta análise.


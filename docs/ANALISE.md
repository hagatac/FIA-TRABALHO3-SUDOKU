# Análise Crítica — Trabalho 3

**Equipe:** [nomes]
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

1. *Solução idêntica?* — _preencher: tabela "tabuleiro × células
   diferentes" (seção 2 de `resultados_auto.md`), nº de pares idênticos e média
   de células diferentes por dificuldade. Lembrar: tabuleiros com mais de uma
   solução podem divergir sem que nenhum esteja errado._
2. *Qual chegou primeiro?* — _preencher: tempo médio de LTN e LBM por
   dificuldade (seção 3) e se a ordem muda._
3. *Estabilidade?* — _preencher: variância do tempo e das violações residuais
   entre as 3 sementes, e em quantos tabuleiros o resultado final muda
   (seção 4)._
4. *Qualidade?* — _preencher: matriz de concordância (seção 5) e se, quando
   um falha, o outro falha no mesmo tabuleiro._

### 3.2 Discussão geral

6. Quando LTN foi melhor? Por quê?
7. Quando LBM foi melhor? Por quê?
8. Qual heurística do MaxSAT teve melhor desempenho? Por quê?
9. Qual dos dois métodos se beneficia mais do MaxSAT?
10. O LBM gerou soluções a partir do vazio? O que isso ilustra?
11. Limitações de cada abordagem.


## 4. Trace de resolução (obrigatório)

Mostre pelo menos 3 casos completos com:
- tabuleiro inicial;
- trace do LTN ou LBM (sat/energia por iteração);
- trace do MaxSAT (violações + células resetadas por iteração);
- solução final e número total de reparos.

## 5. Referências consultadas

- [artigos, blogs, LLMs, Stack Overflow, etc.]

# Trabalho 3 — Raciocínio em NeSy AI: Sudoku 4x4 com LTN, LBM e MaxSAT

**Disciplina:** Fundamentos de Inteligência Artificial

**Professor:** Edjard Mota 

**Alunos:** 
* Adrya Vieira
* Hágata Rodrigues
* Luís Abdalla
* Rafaelly dos Anjos


---

## O que é este trabalho

O material da disciplina apresenta o Sudoku como exemplo de raciocínio em
NeSy AI (slides 7–15), mostra que RBM é um modelo generativo (slide 16) e
que LBM estende RBM com restrições lógicas (slides 18–19).

Você deve implementar e comparar **três formas de raciocinar** sobre a
mesma base de conhecimento (as regras do Sudoku):

1. **LTN** — raciocínio por diferenciação (gradiente).
2. **LBM** — raciocínio por amostragem (SA). Como LBM estende um RBM
   (modelo generativo), ele gera soluções.
3. **MaxSAT repair** — raciocínio simbólico sobre a KB: quando LTN ou
   LBM ficam presos, o MaxSAT identifica quais pistas relaxar e
   re-invoca o solver.

---

## Escopo

- Sudoku 4x4 (16 células, 4 blocos 2x2, valores 1–4).
- 64 variáveis proposicionais x[r,c,k].
- KB com 448 cláusulas base (+ uma unitária por célula pré-preenchida).

---

## Instalação

Requer Python 3.10+.

```bash
python3.10 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

No Windows, o comando de ativação é:

```bash
.venv\Scripts\activate
```

---

## Verificação rápida da instalação

Com o ambiente virtual ativo, execute:

```bash
python -m sudoku.kb
```

Com a KB implementada, deve imprimir `KB vazio: 448` e `KB exemplo: 452`.
Para rodar os testes da KB (inclui a checagem das 288 soluções com SAT):

```bash
python -m tests.test_kb
```

---

## Estrutura do repositório

```
trabalho3-sudoku/
├── README.md                        ← este arquivo (atualize ao terminar)
├── results.csv                      ← resultados dos experimentos (gerado por sudoku.experiments)
├── ENUNCIADO.tex / .pdf             ← enunciado completo
├── requirements.txt
├── .gitignore
├── docs/
│   ├── teoria.md                    ← leitura obrigatória
│   ├── neurosymbolic_resumo.md      ← resumo de NeSy AI
│   ├── ANALISE.md                   ← template que você preenche (entrega)
│   ├── traces_lbm.md                ← traces do LBM (gerado por scripts/lbm_trace.py)
│   ├── traces_maxsat.md             ← traces do MaxSAT (gerado por scripts/maxsat_trace.py)
│   └── resultados_auto.md           ← tabelas geradas por sudoku.analysis (não editar)
├── sudoku/
│   ├── __init__.py
│   ├── kb.py                        ← cláusulas R1–R5 (TODO)
│   ├── ltn_solver.py                ← solucionador LTN (TODO em R2–R4)
│   ├── lbm_solver.py                ← solucionador LBM (TODO)
│   ├── maxsat_repair.py             ← laço MaxSAT (TODO)
│   ├── experiments.py               ← reprodução dos experimentos
│   ├── gen_benchmark.py             ← gera data/benchmark.csv (30 tabuleiros)
│   ├── analysis.py                  ← comparação par a par LTN x LBM
│   └── _grader.py                   ← NÃO MODIFICAR (uso do professor)
├── scripts/
│   ├── calibrate_lbm.py             ← calibração do SA do LBM (λ, T, passos)
│   ├── lbm_report.py                ← números do LBM para o ANALISE.md
│   ├── lbm_trace.py                 ← gera docs/traces_lbm.md (traces do LBM)
│   ├── maxsat_table.py              ← tabelas do MaxSAT (§2.4, perguntas 8 e 9)
│   └── maxsat_trace.py              ← gera docs/traces_maxsat.md (traces do MaxSAT)
├── tests/
│   ├── test_kb.py                   ← testes da KB (448+p, 288 soluções, ...)
│   ├── test_lbm.py                  ← testes do LBM (energia, SA, geração a partir do vazio)
│   └── test_maxsat.py               ← testes do MaxSAT (heurísticas e laço de reparo)
└── data/
    ├── sample_boards.csv            ← 6 tabuleiros de exemplo (do professor)
    └── benchmark.csv                ← 30 tabuleiros (10 easy + 10 medium + 10 hard)
```

---

## Validação cruzada com SAT solver (opcional, recomendado)

A função `write_cnf` em `sudoku/kb.py` exporta sua KB para o formato
DIMACS CNF, que qualquer SAT solver entende. Isso serve para **validar
sua KB de forma independente** do `_grader.py`: se o Minisat disser
`SATISFIABLE`, sua KB está correta.

### Como rodar

**Passo 1 — Gerar o arquivo `.cnf` a partir do seu tabuleiro**

Abra o terminal na raiz do projeto e execute:

```bash
python3 -c "
from sudoku.kb import build_kb, write_cnf
board = [[1,0,0,0],[0,0,4,0],[0,3,0,0],[0,0,0,2]]
kb = build_kb(board)
write_cnf(kb, 'sudoku.cnf')
print(f'KB gerada com {len(kb)} cláusulas')
"
```

Isso cria o arquivo `sudoku.cnf` na raiz do projeto.

**Passo 2 — Instalar um SAT solver (uma vez só)**

No macOS (via Homebrew):

```bash
brew install minisat
```

No Linux (Ubuntu/Debian):

```bash
sudo apt install minisat
```

Alternativa em Python (funciona em qualquer sistema):

```bash
pip install python-sat
```

**Passo 3 — Rodar o solver no arquivo `.cnf`**

Com Minisat:

```bash
minisat sudoku.cnf resultado.txt
```

Saída esperada:

```
SATISFIABLE
```

Ou, se usar `python-sat`:

```bash
python3 -c "
from pysat.solvers import Minisat22
with open('sudoku.cnf') as f:
    lines = [l for l in f if not l.startswith('p') and not l.startswith('c')]
with Minisat22(bootstrap_with=[[int(x) for x in l.split()[:-1]] for l in lines]) as s:
    print('SATISFIABLE' if s.solve() else 'UNSATISFIABLE')
"
```

### Interpretando o resultado

| Resposta | Significado |
|---|---|
| `SATISFIABLE` | Sua KB está correta e o tabuleiro tem solução |
| `UNSATISFIABLE` | Sua KB tem erro (regra mal codificada) OU o tabuleiro é inconsistente |

Se o `_grader.py` disser OK mas o Minisat disser `UNSATISFIABLE`,
há um bug na sua KB.

### Onde encaixar no seu código

Se quiser integrar no `experiments.py`, adicione ao final de `run_one`:

```python
from sudoku.kb import write_cnf
write_cnf(build_kb(board), f"sudoku_{board_idx}.cnf")
```

Isso salva um `.cnf` por instância, útil para debug.

---

## Como rodar os experimentos

Tudo a partir da raiz do projeto, com o ambiente virtual ativo.

**1. Benchmark (30 tabuleiros).** Já está em `data/benchmark.csv`; para
regenerar (semente fixa, resultado idêntico):

```bash
python -m sudoku.gen_benchmark --out data/benchmark.csv --seed 42
```

Os 6 tabuleiros do professor são mantidos e acrescentam-se 8 novos por
dificuldade, todos com solução única (7–8 pistas = easy, 5–6 = medium,
4 = hard). Atenção: 2 dos 6 exemplos do professor (`medium` nº 1 e `hard`
nº 1) **não têm solução** com as pistas dadas e um `hard` tem 2 soluções; só
os métodos com MaxSAT (que relaxam pistas) podem resolver os insatisfatíveis.

**2. Experimentos (3 sementes, todos os métodos):**

```bash
python -m sudoku.experiments \
    --benchmark data/benchmark.csv \
    --out results.csv \
    --methods ltn lbm ltn+maxsat lbm+maxsat \
    --seeds 0 1 2 \
    --timeout 120 \
    --jobs 4 --resume
```

Uma linha por (semente × tabuleiro × método). Métodos com heurística:
`ltn+maxsat:random`, `lbm+maxsat:greedy` etc. (sem sufixo = `degree`).
Colunas: `solved, time, n_viol, v_R1..v_R4, clues_changed, n_repairs, iters,
converged, timeout, error, board_final, difficulty, board_idx, n_solutions`.

Opções úteis: `--jobs N` roda N execuções em paralelo; `--resume` não refaz o
que já está em `--out` (dá para interromper e continuar); `--budget S` para de
iniciar execuções após S segundos. O LTN é a parte lenta (dezenas de segundos
quando não converge) e o LTN+MaxSAT repete o LTN a cada reparo; se estourar o
`--timeout`, a execução fica como não resolvida (`timeout=True`). Aumente o
`--timeout` nesses casos.

**3. Análise par a par (tabelas em Markdown):**

```bash
python -m sudoku.analysis --results results.csv --out docs/resultados_auto.md \
    --readme README.md
```

(`--readme` reescreve a tabela de resultados abaixo, entre os marcadores
`RESULTADOS:INICIO` e `RESULTADOS:FIM`.)

**Definição de "resolvido".** O tabuleiro final é uma grade completa que
satisfaz R1–R4 (`n_viol == 0`). As pistas (R5) são *soft*: `clues_changed`
conta quantas pistas originais o resultado não respeita (sempre 0 em
`ltn`/`lbm` puros; pode ser > 0 com MaxSAT). O laço de reparo usa apenas
R1–R4 como cláusulas.

## Resultados

<!-- RESULTADOS:INICIO -->
Gerado por `python -m sudoku.analysis` a partir de `results.csv` (720 execuções, sementes [0, 1, 2]; 30 tabuleiros). Tempos dependem da máquina. Detalhes em `docs/resultados_auto.md`. Resolvidos = x/n, com n = tabuleiros × sementes rodadas.

### 2.1 Tabuleiros fáceis

| Método | Resolvidos | Tempo (s) | Violações residuais |
|---|---|---|---|
| LTN | 30/30 | 2.36 | 0.00 |
| LBM | 30/30 | 0.08 | 0.00 |
| LTN + MaxSAT(degree) | 30/30 | 1.47 | 0.00 |
| LBM + MaxSAT(degree) | 30/30 | 0.09 | 0.00 |

### 2.2 Tabuleiros médios

| Método | Resolvidos | Tempo (s) | Violações residuais |
|---|---|---|---|
| LTN | 25/30 | 9.50 | 2.07 |
| LBM | 27/30 | 0.51 | 1.30 |
| LTN + MaxSAT(degree) | 27/30 | 15.28 | 1.20 |
| LBM + MaxSAT(degree) | 30/30 | 0.47 | 0.00 |

### 2.3 Tabuleiros difíceis

| Método | Resolvidos | Tempo (s) | Violações residuais |
|---|---|---|---|
| LTN | 23/30 | 13.29 | 3.00 |
| LBM | 27/30 | 1.01 | 0.97 |
| LTN + MaxSAT(degree) | 25/30 | 17.41 | 2.00 |
| LBM + MaxSAT(degree) | 30/30 | 0.97 | 0.00 |
<!-- RESULTADOS:FIM -->

### Hiperparâmetros do LTN e do LBM     
| Método | Valores | Como foram escolhidos |
|---|---|---|
| LBM | `lam=1.0`, T: 1.0 → 0.1 (geométrico), 20 000 passos, 3 reinícios | `python -m scripts.calibrate_lbm` (7 tabuleiros: 6 do professor + vazio; os do template, λ=10 e T 5→0.05, davam ~41% contra ~71% = 100% dos resolvíveis) |
| LTN | Adam, `lr=1e-2`, 2000 iterações, `lambda_prefilled=10`; Exists p=6, Forall p=4, SatAgg p=2; ruído inicial 1e-4; para ao achar tabuleiro válido | Testes nos tabuleiros de `data/benchmark.csv` |

Scripts do LBM: `python -m pytest tests/test_lbm.py`, `python -m scripts.calibrate_lbm` (`--all` usa os 30 do benchmark), `python -m scripts.lbm_report` e `python -m scripts.lbm_trace`.

---

## Entregáveis (no seu repositório GitHub)

1. Código com **todos os `TODO`/`NotImplementedError` resolvidos**.
2. `docs/ANALISE.md` preenchido (≥ 1200 palavras).
3. `README.md` **atualizado** com:
   - instruções de reprodução dos seus experimentos;
   - tabela com os resultados obtidos;
   - link para o vídeo de demonstração (opcional).
4. (Opcional, +5%) `relatorio.pdf` ≤ 6 páginas, formato SBC.

---

## Dúvidas

- Abra uma **issue** no repositório da disciplina.
- Ou mande e-mail para `edjard@icomp.ufam.edu.br`.

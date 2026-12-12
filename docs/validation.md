# Validation

## joey-1 against the reference engine

OneJev `81ce62f` with `serve.patch`, BF16, on CPU, over 32 text questions:

| `qwen35.attention.causal` | Same answer | Largest probability difference |
|---|---|---|
| `false` (published) | 29 of 32 | 0.20 |
| `true` | 27 of 32 | 0.31 |

With `false`, the mean difference per task is between 0.02 and 0.05. Images are accepted, but were not compared.

## elephant-1: effect of the template fix

Private set of 1,208 questions in French and English, with the open then the closed `<think>` block:

| Task | Open | Closed |
|---|---|---|
| Word choice, correct (144 questions) | 126 | 130 |
| Word choice, correct at probability ≥ 0.85 | 65 | 100 |
| Word choice, wrong at probability ≥ 0.85 | 0 | 2 |
| 18-way classification, correct (98 questions) | 78 | 83 |
| First yes/no task, AUC (477 questions) | 0.949 | 0.949 |
| Second yes/no task, AUC (477 questions) | 0.818 | 0.814 |

This build was not run against the reference engine. The only comparison is one request whose reference values (BF16) are published by waseigo,
which is too little to conclude:

| Question | Reference | This build, asked alone (CPU) | This build, first of a group (CPU) | waseigo (CUDA) |
|---|---|---|---|---|
| `route`, probability of billing | 0.999 | 1.000 | 0.999 | 0.990 |
| `urgency`, score | 1.803 | 1.832 | 1.949 | 1.772 |
| `angry`, probability of yes | 0.778 | 0.828 | 0.804 | 0.760 |

## Order of the questions

`check.py` asks 12 public questions alone, then grouped. Measured on CPU:

| Model | Largest probability difference |
|---|---|
| elephant-1 | 0.064 |
| joey-1 | 0.010 |
| joey-1 with `--parallel 1` | 0.000 |

## Not checked yet

- `check.py` on a GPU.
- The rebuild commands of the README in one go: each step was run, but separately.
- Choices between 27 and 52 options, beyond the fact that the server answers.

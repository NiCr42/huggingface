# Validation

## joey-1 against the reference engine

OneJev `81ce62f` with `serve.patch`, BF16, on CPU, over 32 text questions:

| `qwen35.attention.causal` | Same answer | Largest probability difference |
|---|---|---|
| `false` (published) | 29 of 32 | 0.20 |
| `true` | 27 of 32 | 0.31 |

With `false`, the mean difference per task is between 0.02 and 0.05. Images are accepted, but were not compared.

This was measured on the Q8_0 file.

## joey-1: effect of the quantization

`compare.py` asks 120 public questions (24 texts in French and English, 5 questions each), one by one, and compares the probabilities with those
of the BF16 model in llama.cpp, run on CPU. It measures the distance to BF16, not whether the answers are right. Each cell gives CPU / GPU /
GPU with Vulkan.

| File | Mean difference | 95th percentile | Max | Same answer, of 120 |
|---|---|---|---|---|
| BF16 | reference / 0.001 / 0.001 | reference / 0.003 / 0.002 | reference / 0.004 / 0.004 | reference / 120 / 120 |
| Q8_0 | 0.006 / 0.005 / 0.005 | 0.019 / 0.017 / 0.018 | 0.025 / 0.027 / 0.034 | 119 / 119 / 119 |
| Q6_K | 0.014 / 0.010 / 0.010 | 0.034 / 0.024 / 0.031 | 0.049 / 0.063 / 0.054 | 116 / 119 / 119 |
| Q4_K_M | 0.038 / 0.038 / 0.038 | 0.106 / 0.100 / 0.104 | 0.154 / 0.138 / 0.146 | 112 / 115 / 114 |
| Q4_K_S | 0.038 / 0.038 / 0.039 | 0.124 / 0.127 / 0.122 | 0.186 / 0.163 / 0.176 | 116 / 115 / 115 |
| IQ4_XS | 0.037 / 0.037 / 0.037 | 0.104 / 0.112 / 0.115 | 0.143 / 0.139 / 0.137 | 115 / 115 / 115 |

The BF16 row shows the effect of the GPU alone: almost none.

The test does not separate the three 4-bit files. Every answer that changed was a close call: in BF16, the first two options were at most 0.17
apart.

### CPU and GPU

`check.py` passes on the six files on CPU and on GPU. Largest probability difference between the two, for the
same question asked the same way:

| BF16 | Q8_0 | Q6_K | Q4_K_M | Q4_K_S | IQ4_XS |
|---|---|---|---|---|---|
| 0.002 | 0.006 | 0.069 | 0.016 | 0.008 | 0.055 |

The two large values come from one ambiguous question (which team handles a broken parcel with a refund request).

## elephant-1: effect of the quantization

Same method. The last row is the first published Q4_K_M, made by mradermacher without an importance matrix.

| File | Mean difference | 95th percentile | Max | Same answer, of 120 |
|---|---|---|---|---|
| Q8_0 | 0.008 / 0.007 / 0.008 | 0.029 / 0.023 / 0.029 | 0.051 / 0.040 / 0.051 | 119 / 119 / 119 |
| Q6_K | 0.020 / 0.014 / 0.014 | 0.082 / 0.047 / 0.054 | 0.122 / 0.076 / 0.082 | 118 / 119 / 119 |
| Q4_K_M | 0.032 / 0.028 / 0.029 | 0.102 / 0.093 / 0.096 | 0.288 / 0.230 / 0.204 | 115 / 116 / 115 |
| Q4_K_S | 0.034 / 0.029 / 0.028 | 0.125 / 0.102 / 0.105 | 0.311 / 0.201 / 0.204 | 114 / 116 / 115 |
| IQ4_XS | 0.033 / 0.030 / 0.030 | 0.120 / 0.107 / 0.110 | 0.135 / 0.143 / 0.159 | 117 / 117 / 117 |
| first Q4_K_M | 0.043 / 0.044 / 0.043 | 0.135 / 0.168 / 0.169 | 0.405 / 0.369 / 0.370 | 113 / 113 / 114 |

- The mean does not separate the three 4-bit files. The smaller maximum of IQ4_XS comes from a few questions only.
- Unlike joey-1, some answers that changed were not close calls: in BF16, the first two options were up to 0.28 apart with Q4_K_M and Q4_K_S,
  0.16 with IQ4_XS.
- Both Q4_K_M and IQ4_XS are closer to BF16 than the first Q4_K_M: on GPU, by 0.015 (95% interval: 0.006 to 0.024) and 0.014 (0.004 to 0.024).

`check.py` passes on the six files on CPU, and on the five quantized files on GPU.

## Importance matrix

Computed on BF16 with the decision metadata, from the 200 decision prompts of `calibration.py` (about 27,000 tokens, other texts and questions
than `compare.py`). Mean difference with BF16, and 95% interval of the gain, over the 24 texts:

| Model | File | Device | Without | With | Gain, 95% interval |
|---|---|---|---|---|---|
| elephant-1 | Q4_K_M | CPU | 0.043 | 0.032 | 0.001 to 0.022 |
| | | GPU | 0.041 | 0.028 | 0.004 to 0.022 |
| | Q4_K_S | CPU | 0.045 | 0.034 | 0.001 to 0.021 |
| | | GPU | 0.042 | 0.029 | 0.003 to 0.022 |
| | IQ4_XS | CPU | 0.044 | 0.033 | 0.004 to 0.019 |
| | | GPU | 0.039 | 0.030 | 0.003 to 0.016 |
| joey-1 | Q6_K | CPU | 0.014 | 0.014 | -0.002 to 0.002 |
| | Q4_K_M | CPU | 0.038 | 0.034 | -0.002 to 0.010 |
| | Q4_K_S | CPU | 0.038 | 0.034 | -0.003 to 0.010 |
| | IQ4_XS | CPU | 0.037 | 0.039 | -0.009 to 0.005 |

It helps the 4-bit files of elephant-1, so they use one. For joey-1, every interval contains zero, so no file does. The gain is on the
probabilities: the number of changed answers hardly moves. The calibration texts were written in the same style as the test ones, so the gain on
other texts may be smaller.

## elephant-1: effect of the template fix

Measured on the first published Q4_K_M, not on the current files. Private set of 1,208 questions in French and English, with the open then the
closed `<think>` block:

| Task | Open | Closed |
|---|---|---|
| Word choice, correct (144 questions) | 126 | 130 |
| Word choice, correct at probability ≥ 0.85 | 65 | 100 |
| Word choice, wrong at probability ≥ 0.85 | 0 | 2 |
| 18-way classification, correct (98 questions) | 78 | 83 |
| First yes/no task, AUC (477 questions) | 0.949 | 0.949 |
| Second yes/no task, AUC (477 questions) | 0.818 | 0.814 |

elephant-1 was not run against the reference engine. The only comparison is one request whose reference values (BF16) are published by waseigo,
which is too little to conclude:

| Question | Reference | First Q4_K_M, asked alone (CPU) | First Q4_K_M, first of a group (CPU) | waseigo (CUDA) |
|---|---|---|---|---|
| `route`, probability of billing | 0.999 | 1.000 | 0.999 | 0.990 |
| `urgency`, score | 1.803 | 1.832 | 1.949 | 1.772 |
| `angry`, probability of yes | 0.778 | 0.828 | 0.804 | 0.760 |

## Order of the questions

`check.py` asks 12 public questions alone, then grouped. Largest probability difference:

| Model | CPU | GPU |
|---|---|---|
| elephant-1 BF16 | 0.021 | not measured |
| elephant-1 Q8_0 | 0.022 | 0.032 |
| elephant-1 Q6_K | 0.018 | 0.052 |
| elephant-1 Q4_K_M | 0.006 | 0.007 |
| elephant-1 Q4_K_S | 0.010 | 0.014 |
| elephant-1 IQ4_XS | 0.080 | 0.048 |
| joey-1 BF16 | 0.017 | 0.013 |
| joey-1 Q8_0 | 0.010 | 0.014 |
| joey-1 Q8_0 with `--parallel 1` | 0.000 | not measured |
| joey-1 Q6_K | 0.054 | 0.030 |
| joey-1 Q4_K_M | 0.009 | 0.013 |
| joey-1 Q4_K_S | 0.037 | 0.031 |
| joey-1 IQ4_XS | 0.041 | 0.005 |

## Not checked yet

- elephant-1 against the reference engine, and its BF16 file on a GPU.
- The rebuild commands of the README in one go: each step was run, but separately.
- Choices between 27 and 52 options, beyond the fact that the server answers.

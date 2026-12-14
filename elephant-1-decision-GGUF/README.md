---
license: other
license_name: mit-and-apache-2.0
license_link: LICENSE
base_model: baselabs/elephant-1
base_model_relation: quantized
library_name: gguf
pipeline_tag: text-classification
language:
- en
tags:
- gguf
- decision-model
- system-one
- llama-cpp
- vision
---

# elephant-1 — decision-ready GGUF

GGUF build of [`baselabs/elephant-1`](https://huggingface.co/baselabs/elephant-1) (9B decision model by Base Labs at Baseten,
fine-tuned from Qwen3.5-9B) that answers `POST /v1/systemone` in llama.cpp.

This is an unofficial conversion, not affiliated with Baseten, Alibaba Cloud or Qwen.

| File | Size | Content |
|---|---|---|
| `elephant-1-BF16.gguf` | 17.92 GB | language model, not quantized |
| `elephant-1-Q8_0.gguf` | 9.53 GB | language model, very close to BF16: the default choice |
| `elephant-1-Q6_K.gguf` | 7.36 GB | language model, small loss |
| `elephant-1-Q4_K_M.gguf` | 5.68 GB | language model, 4-bit, for CPU |
| `elephant-1-Q4_K_S.gguf` | 5.36 GB | language model, 4-bit |
| `elephant-1-IQ4_XS.gguf` | 5.26 GB | language model, 4-bit, the smallest, slower on CPU |
| `mmproj-elephant-1-Q8_0.gguf` | 0.62 GB | vision tower, Q8_0, for all of them |
| `graft.py`, `systemone.jinja` | | script and template used to add the decision metadata |

With a 4-bit file, a few answers change, and not only when two options are close. See [Checks](#checks).

## What was changed

Converted from the original safetensors with llama.cpp v1.0.0 `convert_hf_to_gguf.py --no-nextn --outtype bf16` (the checkpoint has no MTP
tensors although its config announces one layer), quantized with `llama-quantize`, then the decision metadata was added. The three 4-bit files
use an importance matrix computed from 200 decision prompts in French and English.

The first version of this repository held the Q4_K_M of [`mradermacher/elephant-1-GGUF`](https://huggingface.co/mradermacher/elephant-1-GGUF).

Added metadata: `qwen35.decision.type = openjev`, `qwen35.attention.causal = false`, temperatures of 1.0 (the source model has no
`calibration.json`) and a `systemone` prompt template.

**Template fix:** the template is the one from `waseigo/elephant-1-decision-GGUF`, which ends with an open `<think>\n`. The reference engine
renders the prompt with `enable_thinking=False`, which closes the block (`<think>\n\n</think>\n\n`). This build closes it.

## Usage

```bash
llama-server -m elephant-1-Q8_0.gguf --mmproj mmproj-elephant-1-Q8_0.gguf \
  --ctx-size 16384 --batch-size 8192 --ubatch-size 8192
```

The prompt must fit in one `--ubatch-size` (non-causal attention). Tested with llama.cpp v1.0.0 (build 12359).

```bash
curl http://127.0.0.1:8080/v1/systemone -H 'Content-Type: application/json' -d '{
  "model": "elephant-1",
  "state": "I was charged twice this month, please refund one of them.",
  "questions": {"refund": {"type": "noul", "instructions": "Is the customer asking for a refund?"}}
}'
```

## Checks

**Quantization.** Probabilities compared with those of the BF16 model in llama.cpp (run on CPU), over 120 questions in French and English. Each
cell gives CPU / GPU / GPU with Vulkan:

| File | Mean difference | Max | Same answer, of 120 |
|---|---|---|---|
| Q8_0 | 0.008 / 0.007 / 0.008 | 0.051 / 0.040 / 0.051 | 119 / 119 / 119 |
| Q6_K | 0.020 / 0.014 / 0.014 | 0.122 / 0.076 / 0.082 | 118 / 119 / 119 |
| Q4_K_M | 0.032 / 0.028 / 0.029 | 0.288 / 0.230 / 0.204 | 115 / 116 / 115 |
| Q4_K_S | 0.034 / 0.029 / 0.028 | 0.311 / 0.201 / 0.204 | 114 / 116 / 115 |
| IQ4_XS | 0.033 / 0.030 / 0.030 | 0.135 / 0.143 / 0.159 | 117 / 117 / 117 |
| first published Q4_K_M | 0.043 / 0.044 / 0.043 | 0.405 / 0.369 / 0.370 | 113 / 113 / 114 |

**Template fix.** Measured on the first published Q4_K_M, with a private set of 1,208 questions in French and English, compared with the open
`<think>` template: correct word choices at ≥ 0.85 probability went from 65 to 100 of 144 (errors: 0 to 2), and 18-way classification from 78 to
83 of 98. Yes/no questions on pages were unchanged (AUC 0.949 before and after on one task, 0.818 and 0.814 on the other).

These files were not compared with the reference engine.

## Known limitations

**Attention mask.** The original model uses a *block*-bidirectional mask: the state never attends to the question. llama.cpp runs the whole
prompt as one bidirectional block, so probabilities differ slightly from the reference engine.

**Order of the questions.** When a request holds several questions, llama.cpp v1.0.0 evaluates the state apart for the first question of each
group of `--parallel` questions (4 by default), and only for that one. The same question can therefore get a slightly different probability
in first position: on 12 public questions, up to 0.08 with IQ4_XS and 0.05 with the other files. `--parallel 1` makes the answers
independent of the order.

**Number of options.** Up to 26 options, the labels are those of the reference engine (A to Z). From 27 to 52, llama.cpp continues with a to z
where the reference uses AA, AB…: these requests are answered, but their quality was not checked. Above 52, llama.cpp returns HTTP 400 (the
reference accepts 256).

## Credits and license

- Model: Base Labs, Baseten — modifications under the MIT License.
- Base model: Qwen3.5-9B, Copyright 2026 Alibaba Cloud, Apache License 2.0.
- Decision template and metadata approach: [`waseigo/elephant-1-decision-GGUF`](https://huggingface.co/waseigo/elephant-1-decision-GGUF).

See [LICENSE](LICENSE) and [NOTICE](NOTICE).

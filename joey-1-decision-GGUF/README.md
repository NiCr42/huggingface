---
license: other
license_name: mit-and-apache-2.0
license_link: LICENSE
base_model: baselabs/joey-1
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

# joey-1 — decision-ready GGUF

GGUF build of [`baselabs/joey-1`](https://huggingface.co/baselabs/joey-1) (2B decision model by Base Labs at Baseten,
fine-tuned from Qwen3.5-2B) that answers `POST /v1/systemone` in llama.cpp.

This is an unofficial conversion, not affiliated with Baseten, Alibaba Cloud or Qwen.

| File | Size | Content |
|---|---|---|
| `joey-1-BF16.gguf` | 4.79 GB | language model, not quantized |
| `joey-1-Q8_0.gguf` | 2.55 GB | language model, very close to BF16: the default choice |
| `joey-1-Q6_K.gguf` | 1.97 GB | language model, small loss |
| `joey-1-Q4_K_M.gguf` | 1.57 GB | language model, 4-bit |
| `joey-1-Q4_K_S.gguf` | 1.50 GB | language model, 4-bit |
| `joey-1-IQ4_XS.gguf` | 1.48 GB | language model, 4-bit, the smallest |
| `mmproj-joey-1-Q8_0.gguf` | 0.36 GB | vision tower, Q8_0, for all of them |
| `graft.py`, `systemone.jinja` | | script and template used to add the decision metadata |

With a 4-bit file, the answer can change when two options are close. See [Checks](#checks).

## What was changed

Converted from the original safetensors with llama.cpp v1.0.0 `convert_hf_to_gguf.py --no-nextn --outtype bf16` (the checkpoint has no MTP
tensors although its config announces one layer), quantized with `llama-quantize` without an importance matrix, then the decision metadata was
added.

Added metadata: `qwen35.decision.type = openjev`, `qwen35.attention.causal = false`, temperatures of 1.0 (the source model has no
`calibration.json`) and a `systemone` prompt template.

The template is the one from `waseigo/elephant-1-decision-GGUF`, with the `<think>` block closed (`<think>\n\n</think>\n\n`), as the reference
engine renders it (`enable_thinking=False`).

## Usage

```bash
llama-server -m joey-1-Q8_0.gguf --mmproj mmproj-joey-1-Q8_0.gguf \
  --ctx-size 16384 --batch-size 8192 --ubatch-size 8192
```

The prompt must fit in one `--ubatch-size` (non-causal attention). Tested with llama.cpp v1.0.0 (build 12359).

```bash
curl http://127.0.0.1:8080/v1/systemone -H 'Content-Type: application/json' -d '{
  "model": "joey-1",
  "state": "I was charged twice this month, please refund one of them.",
  "questions": {"refund": {"type": "noul", "instructions": "Is the customer asking for a refund?"}}
}'
```

## Checks

**Reference engine.** The Q8_0 file was compared on CPU with the reference engine (OneJev `81ce62f` + `serve.patch`, BF16) on 32 text
questions in French and English: same answer on 29 of 32, mean probability difference per task between 0.02 and 0.05, maximum 0.20.
Images load and are answered, but were not compared with the reference.

**Quantization.** Probabilities compared with those of the BF16 model in llama.cpp (run on CPU), over 120 other questions in French and
English. Each cell gives CPU / GPU / GPU with Vulkan:

| File | Mean difference | Max | Same answer, of 120 |
|---|---|---|---|
| BF16 | reference / 0.001 / 0.001 | reference / 0.004 / 0.004 | reference / 120 / 120 |
| Q8_0 | 0.006 / 0.005 / 0.005 | 0.025 / 0.027 / 0.034 | 119 / 119 / 119 |
| Q6_K | 0.014 / 0.010 / 0.010 | 0.049 / 0.063 / 0.054 | 116 / 119 / 119 |
| Q4_K_M | 0.038 / 0.038 / 0.038 | 0.154 / 0.138 / 0.146 | 112 / 115 / 114 |
| Q4_K_S | 0.038 / 0.038 / 0.039 | 0.186 / 0.163 / 0.176 | 116 / 115 / 115 |
| IQ4_XS | 0.037 / 0.037 / 0.037 | 0.143 / 0.139 / 0.137 | 115 / 115 / 115 |

Every answer that changed was a close call in BF16.

## Known limitations

**Attention mask.** The original model uses a *block*-bidirectional mask: the state never attends to the question. llama.cpp runs the whole
prompt as one bidirectional block, so probabilities differ slightly from the reference engine.

**Order of the questions.** When a request holds several questions, llama.cpp v1.0.0 evaluates the state apart for the first question of each
group of `--parallel` questions (4 by default), and only for that one. The same question can therefore get a slightly different probability
in first position: on 12 public questions, up to 0.02 with BF16 and Q8_0, and 0.05 with the
other files. `--parallel 1` makes the answers independent of the order.

**Number of options.** Up to 26 options, the labels are those of the reference engine (A to Z). From 27 to 52, llama.cpp continues with a to z
where the reference uses AA, AB…: these requests are answered, but their quality was not checked. Above 52, llama.cpp returns HTTP 400 (the
reference accepts 256).

## Credits and license

- Model: Base Labs, Baseten — modifications under the MIT License.
- Base model: Qwen3.5-2B, Copyright 2026 Alibaba Cloud, Apache License 2.0.
- Decision template and metadata approach: [`waseigo/elephant-1-decision-GGUF`](https://huggingface.co/waseigo/elephant-1-decision-GGUF).

See [LICENSE](LICENSE) and [NOTICE](NOTICE).

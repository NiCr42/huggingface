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

| File | Content |
|---|---|
| `joey-1-Q8_0.gguf` | language model, Q8_0 |
| `mmproj-joey-1-Q8_0.gguf` | vision tower, Q8_0 |
| `graft.py`, `systemone.jinja` | script and template used to add the decision metadata |

## What was changed

Converted from the original safetensors with llama.cpp v1.0.0 `convert_hf_to_gguf.py --no-nextn --outtype q8_0` (the checkpoint has no MTP
tensors although its config announces one layer), then the decision metadata was added.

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

Compared on CPU with the reference engine (OneJev `81ce62f` + `serve.patch`, BF16) on 32 text questions in French and English:
same answer on 29 of 32, mean probability difference per task between 0.02 and 0.05, maximum 0.20. Images load and are answered, but were not
compared with the reference.

## Known limitations

**Attention mask.** The original model uses a *block*-bidirectional mask: the state never attends to the question. llama.cpp runs the whole
prompt as one bidirectional block, so probabilities differ slightly from the reference engine.

**Order of the questions.** When a request holds several questions, llama.cpp v1.0.0 evaluates the state apart for the first question of each
group of `--parallel` questions (4 by default), and only for that one. The same question can therefore get a slightly different probability
in first position: up to 0.01 on 12 public questions. `--parallel 1` makes the answers independent of the order.

**Number of options.** Up to 26 options, the labels are those of the reference engine (A to Z). From 27 to 52, llama.cpp continues with a to z
where the reference uses AA, AB…: these requests are answered, but their quality was not checked. Above 52, llama.cpp returns HTTP 400 (the
reference accepts 256).

## Credits and license

- Model: Base Labs, Baseten — modifications under the MIT License.
- Base model: Qwen3.5-2B, Copyright 2026 Alibaba Cloud, Apache License 2.0.
- Decision template and metadata approach: [`waseigo/elephant-1-decision-GGUF`](https://huggingface.co/waseigo/elephant-1-decision-GGUF).

See [LICENSE](LICENSE) and [NOTICE](NOTICE).

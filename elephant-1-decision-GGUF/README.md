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

| File | Content |
|---|---|
| `elephant-1-Q4_K_M.gguf` | language model, Q4_K_M |
| `mmproj-elephant-1-Q8_0.gguf` | vision tower, Q8_0 |
| `graft.py`, `systemone.jinja` | script and template used to add the decision metadata |

## What was changed

No weight was changed. The tensors are those of [`mradermacher/elephant-1-GGUF`](https://huggingface.co/mradermacher/elephant-1-GGUF), taken from
`waseigo/elephant-1-decision-GGUF`. Only the prompt template differs from the latter.

Added metadata: `qwen35.decision.type = openjev`, `qwen35.attention.causal = false`, temperatures of 1.0 (the source model has no
`calibration.json`) and a `systemone` prompt template.

**Template fix:** the `waseigo` template ends with an open `<think>\n`. The reference engine renders the prompt with `enable_thinking=False`, which
closes the block (`<think>\n\n</think>\n\n`). This build closes it.

## Usage

```bash
llama-server -m elephant-1-Q4_K_M.gguf --mmproj mmproj-elephant-1-Q8_0.gguf \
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

On a private set of 1,208 questions in French and English, compared with the open `<think>` template: correct word choices at ≥ 0.85
probability went from 65 to 100 of 144 (errors: 0 to 2), and 18-way classification from 78 to 83 of 98. Yes/no questions on pages were
unchanged (AUC 0.949 before and after on one task, 0.818 and 0.814 on the other). This build was not compared with the reference engine.

## Known limitations

**Attention mask.** The original model uses a *block*-bidirectional mask: the state never attends to the question. llama.cpp runs the whole
prompt as one bidirectional block, so probabilities differ slightly from the reference engine.

**Order of the questions.** When a request holds several questions, llama.cpp v1.0.0 evaluates the state apart for the first question of each
group of `--parallel` questions (4 by default), and only for that one. The same question can therefore get a slightly different probability
in first position: up to 0.06 on 12 public questions. `--parallel 1` makes the answers independent of the order.

**Number of options.** Up to 26 options, the labels are those of the reference engine (A to Z). From 27 to 52, llama.cpp continues with a to z
where the reference uses AA, AB…: these requests are answered, but their quality was not checked. Above 52, llama.cpp returns HTTP 400 (the
reference accepts 256).

## Credits and license

- Model: Base Labs, Baseten — modifications under the MIT License.
- Base model: Qwen3.5-9B, Copyright 2026 Alibaba Cloud, Apache License 2.0.
- Decision template and metadata approach: [`waseigo/elephant-1-decision-GGUF`](https://huggingface.co/waseigo/elephant-1-decision-GGUF).
- Q4_K_M weights and Q8_0 vision tower: [`mradermacher/elephant-1-GGUF`](https://huggingface.co/mradermacher/elephant-1-GGUF).

See [LICENSE](LICENSE) and [NOTICE](NOTICE).

# Decision metadata

llama.cpp answers `POST /v1/systemone` only if the GGUF declares a decision model. Otherwise it returns HTTP 501, "This model is not a
decision model". `graft.py` adds the missing keys and copies the weights unchanged.

| Key | Value | Why |
|---|---|---|
| `qwen35.decision.type` | `openjev` | reads the logits of the option letters at the last token, like `slot_lm` in the reference engine |
| `qwen35.attention.causal` | `false` | the models were trained with bidirectional attention |
| `qwen35.decision.temperature.{choice,score,noul}` | `1.0` | the source models have no `calibration.json` |
| `tokenizer.chat_template.systemone` | `systemone.jinja` | lays out the prompt as in training |

The same recipe fits both models: their `config.json` files declare the same `readout: slot_lm`, `full_attention: block_bidirectional` and
`linear_attention: causal`.

## Prompt template

`systemone.jinja` comes from `waseigo/elephant-1-decision-GGUF`, with one change: the `<think>` block is closed.

| | End of the prompt |
|---|---|
| waseigo | `<think>\n` |
| this repository | `<think>\n\n</think>\n\n` |

The reference engine (`qev/engine.py`, OneJev commit `81ce62f`) renders the prompt with `enable_thinking=False`, which closes the block. The
answer is read at the very next token, so an open block reads it at a position the model was not trained on.

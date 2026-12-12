# Limitations

They apply to both models. Observed with llama.cpp v1.0.0 (build 12359).

## Attention mask

The original mask is bidirectional *by blocks*: the state never attends to the question. llama.cpp runs the whole prompt as one block, so the
state does see the question and probabilities differ slightly from the reference engine.

## Order of the questions

In a request with several questions, llama.cpp evaluates the common prefix apart for the first question of each group of `--parallel` questions
(4 by default). The others are evaluated again from the start, because `can_split()` is false for a decision without causal attention
(`tools/server/server-context.cpp`). The server log shows it: `cached n_tokens` is 0 for every question but the first.

The probability of a question therefore depends slightly on its position. `--parallel 1` removes this effect. Nothing shows that the first
position is closer to the reference, so grouping questions is not a way to gain accuracy. Figures: [validation](validation.md#order-of-the-questions).

## Number of options

| Options | llama.cpp | Reference engine |
|---|---|---|
| 1 to 26 | A to Z | A to Z |
| 27 to 52 | a to z, quality not checked | AA, AB… |
| 53 to 256 | HTTP 400 | two-letter labels |

## Prompt length

The whole prompt must fit in one `--ubatch-size` (8192 in the examples). The models were trained on at most 16,384 tokens.

## Language

The original models declare English only.

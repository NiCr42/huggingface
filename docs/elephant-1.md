# elephant-1

9B decision model, published here as Q4_K_M. The build commands are in the [README](../README.md#rebuild).

## Origin

1. `baselabs/elephant-1`: original model, fine-tuned from Qwen3.5-9B.
2. `mradermacher/elephant-1-GGUF`: Q4_K_M quantization, without decision metadata.
3. `waseigo/elephant-1-decision-GGUF` (revision `6494b79c`): adds the metadata and the template.
4. This build: closes the `<think>` block of the template, see [decision metadata](decision-metadata.md#prompt-template).

Compared with the file of step 3, the 427 tensors and the metadata keys are identical. Only the template value differs. The vision tower
(`mmproj`) is copied as is and renamed.

## Files

| File | Bytes | SHA-256 (start) |
|---|---|---|
| `elephant-1-Q4_K_M.gguf` | 5,629,111,648 | `a4c6dca4` |
| `mmproj-elephant-1-Q8_0.gguf` | 624,229,760 | `6906d682` |

Memory: about 8.1 GB of VRAM with `--ctx-size 16384 --ubatch-size 8192` and the vision tower.

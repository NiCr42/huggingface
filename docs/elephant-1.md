# elephant-1

9B decision model, converted from the original weights to BF16, then quantized to five formats. The build commands are in the
[README](../README.md#rebuild).

## Conversion

- Source: `baselabs/elephant-1`, revision `2e80345f` (`model.safetensors` SHA-256 starts with `682f0234`), fine-tuned from Qwen3.5-9B.
- Converted once to BF16, then quantized with `llama-quantize`.
- Q4_K_M, Q4_K_S and IQ4_XS use an importance matrix, which brings them [closer to BF16](validation.md#importance-matrix). `llama-imatrix`
  computes it on BF16, from the 200 public prompts of `calibration.py`. Q8_0 and Q6_K do not use it.
- `--no-nextn`: `config.json` announces an MTP layer, but the checkpoint has no tensor for it.
- `graft.py` adds the [decision metadata](decision-metadata.md) and sets `general.name`, which the converter takes from the folder name.

## Files

| File | Bits per weight | Bytes | SHA-256 (start) |
|---|---|---|---|
| `elephant-1-BF16.gguf` | 16.00 | 17,920,696,704 | `8a32dea6` |
| `elephant-1-Q8_0.gguf` | 8.50 | 9,527,501,184 | `7eb06e88` |
| `elephant-1-Q6_K.gguf` | 6.57 | 7,359,259,008 | `dec2f276` |
| `elephant-1-Q4_K_M.gguf` | 5.07 | 5,681,013,344 | `3d1b7f94` |
| `elephant-1-Q4_K_S.gguf` | 4.78 | 5,357,920,864 | `738d7910` |
| `elephant-1-IQ4_XS.gguf` | 4.69 | 5,259,354,720 | `c656fc6d` |
| `mmproj-elephant-1-Q8_0.gguf` | | 624,229,888 | `f87b91d7` |

Which one to choose: Q8_0 by default, Q6_K to save space, IQ4_XS if size matters most (Q4_K_M on CPU, where it is faster). BF16 is not
quantized: it is the reference, and the source for other formats. The three 4-bit files are equally far from BF16, and can change answers that
were not close, see [validation](validation.md#elephant-1-effect-of-the-quantization).

Memory, Q4_K_M: about 8.1 GB of VRAM with `--ctx-size 16384 --ubatch-size 8192` and the vision tower.

## First published files

The first Q4_K_M (`a4c6dca4`) held the weights of `mradermacher/elephant-1-GGUF`, with the metadata of `waseigo/elephant-1-decision-GGUF`. It had
427 tensors instead of 379: the converter of llama.cpp v1.0.0 merges two pairs of tensors in each of the 24 linear attention layers.

The first vision tower (`6906d682`) holds the same tensors as this one. Only the license and tags metadata differ.

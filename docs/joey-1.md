# joey-1

2B decision model, converted from the original weights to BF16, then quantized to five formats. The build commands are in the [README](../README.md#rebuild).

## Conversion

- Source: `baselabs/joey-1`, revision `87eb48ac` (`model.safetensors` SHA-256 starts with `4c503ade`), fine-tuned from Qwen3.5-2B.
- Converted once to BF16, then quantized with `llama-quantize`, without an importance matrix: it brought
  [no measurable gain](validation.md#importance-matrix).
- `--no-nextn`: `config.json` announces an MTP layer, but the checkpoint has no tensor for it. Without the option, the GGUF declares 25 blocks
  instead of 24.
- `graft.py` adds the [decision metadata](decision-metadata.md) and sets `general.name`, which the converter takes from the folder name.

## Pitfalls

- transformers 4 fails with `Tokenizer class Qwen3_5Tokenizer does not exist`. Version 5.2 or later is needed (5.27.1 was used).
- numpy prints "invalid value" warnings during quantization. They come from near-zero rows (about 1e-37) of
  `layers.0.linear_attn.in_proj_qkv`. The resulting GGUF was checked: it holds only finite values.

## Files

| File | Bits per weight | Bytes | SHA-256 (start) |
|---|---|---|---|
| `joey-1-BF16.gguf` | 16.00 | 4,792,828,064 | `2a724a9a` |
| `joey-1-Q8_0.gguf` | 8.51 | 2,552,357,024 | `06261b25` |
| `joey-1-Q6_K.gguf` | 6.57 | 1,973,568,672 | `b38a3575` |
| `joey-1-Q4_K_M.gguf` | 5.22 | 1,571,274,912 | `2717036c` |
| `joey-1-Q4_K_S.gguf` | 4.98 | 1,499,693,216 | `4ca2b696` |
| `joey-1-IQ4_XS.gguf` | 4.93 | 1,483,829,408 | `bed2e581` |
| `mmproj-joey-1-Q8_0.gguf` | | 364,664,544 | `a997e8a5` |

Which one to choose: Q8_0 by default, Q6_K to save space, IQ4_XS if size matters most. BF16 is not quantized: it is the
reference, and the source for other formats. The three 4-bit files are equally far from BF16, see
[validation](validation.md#joey-1-effect-of-the-quantization).

The first published Q8_0 (`50e582f6`) and vision tower (`8efc6325`) hold the same tensors as these. Only metadata differs: `general.basename`
and `general.version` were added, and the `general.name` of the vision tower is now `Joey 1` instead of `Hf`.

Memory, Q8_0: about 3.9 GB of VRAM with `--ctx-size 16384 --ubatch-size 8192` and the vision tower.

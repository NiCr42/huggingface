# joey-1

2B decision model, converted from the original weights and published here as Q8_0. The build commands are in the
[README](../README.md#rebuild).

## Conversion

- Source: `baselabs/joey-1`, revision `87eb48ac` (`model.safetensors` SHA-256 starts with `4c503ade`), fine-tuned from Qwen3.5-2B.
- Q8_0, because the model is small enough not to need a stronger quantization.
- `--no-nextn`: `config.json` announces an MTP layer, but the checkpoint has no tensor for it. Without the option, the GGUF declares 25 blocks
  instead of 24.
- `graft.py` adds the [decision metadata](decision-metadata.md) and sets `general.name`, which the converter takes from the folder name.

## Pitfalls

- transformers 4 fails with `Tokenizer class Qwen3_5Tokenizer does not exist`. Version 5.2 or later is needed (5.27.1 was used).
- numpy prints "invalid value" warnings during quantization. They come from near-zero rows (about 1e-37) of
  `layers.0.linear_attn.in_proj_qkv`. The resulting GGUF was checked: it holds only finite values.

## Files

| File | Bytes | SHA-256 (start) |
|---|---|---|
| `joey-1-Q8_0.gguf` | 2,552,356,928 | `50e582f6` |
| `mmproj-joey-1-Q8_0.gguf` | 364,664,480 | `8efc6325` |

Memory: about 3.9 GB of VRAM with `--ctx-size 16384 --ubatch-size 8192` and the vision tower.

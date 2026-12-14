# Decision-ready GGUF builds

Sources of two Hugging Face repositories. They make elephant-1 and joey-1 (decision models by Base Labs, Baseten) answer
`POST /v1/systemone` in llama.cpp. The GGUF files are not in git: Hugging Face hosts them.

| Folder | Hugging Face |
|---|---|
| `elephant-1-decision-GGUF/` | `NiCr42/elephant-1-decision-GGUF` |
| `joey-1-decision-GGUF/` | `NiCr42/joey-1-decision-GGUF` |

Each folder holds the model card, `LICENSE` and `NOTICE`. `graft.py` and `systemone.jinja` are shared, and published with both models.

## Documentation

- [Decision metadata](docs/decision-metadata.md): the GGUF keys and the prompt template
- [elephant-1](docs/elephant-1.md) and [joey-1](docs/joey-1.md): origin, conversion and files of each model
- [Limitations](docs/limitations.md): differences with the reference engine
- [Validation](docs/validation.md): what was measured, and what was not
- [Licensing and credits](docs/licensing.md)

## Rebuild

```bash
git clone --depth 1 --branch v1.0.0 https://github.com/ggml-org/llama.cpp
uv venv --python 3.13 venv
uv pip install --python venv/bin/python --index-strategy unsafe-best-match \
  -r llama.cpp/requirements/requirements-convert_hf_to_gguf.txt ./llama.cpp/gguf-py
uv pip install --python venv/bin/python --index-strategy unsafe-best-match \
  --extra-index-url https://download.pytorch.org/whl/cpu "transformers>=5.2" torchvision accelerate
```

transformers 5 is required: version 4 does not know joey-1's tokenizer class. It also installs `hf`, the Hugging Face client used below.

**joey-1** (source revision `87eb48ac`)

```bash
cmake -S llama.cpp -B llama.cpp/build && cmake --build llama.cpp/build --target llama-quantize -j
make joey-1          # the vision tower, BF16, Q8_0, Q6_K, Q4_K_M, Q4_K_S, IQ4_XS
make joey-1-Q6_K     # or a single format
```

`make` skips the files that already exist, so an interrupted build resumes where it stopped. Intermediate files are in `work/`. Details, and the
warnings to expect, are in [joey-1](docs/joey-1.md).

**elephant-1** (source revision `6494b79c`)

```bash
venv/bin/hf download waseigo/elephant-1-decision-GGUF --revision 6494b79c57cdac75edccf3661889975618175b3b --local-dir waseigo
venv/bin/python graft.py waseigo/elephant-1-Q4_K_M.gguf elephant-1-decision-GGUF/elephant-1-Q4_K_M.gguf
cp waseigo/elephant-1.mmproj-Q8_0.gguf elephant-1-decision-GGUF/mmproj-elephant-1-Q8_0.gguf
```

## Check

Both need `llama-server` in the `PATH`; `make` starts it, then stops it. They run on CPU unless `GPU` names a device of
`llama-server --list-devices`.

```bash
make check-joey-1-Q8_0 GPU=Vulkan0
make compare-joey-1-Q4_K_M GPU=Vulkan0
```

- `check.py` asks 12 public questions alone, then grouped, and prints how much the probabilities move. It fails if an obvious answer is wrong or
  if the limit of 52 options changes. It also runs alone on any server: `python3 check.py http://127.0.0.1:8080`.
- `compare.py` asks 120 public questions and prints how far the answers are from those of the BF16 model, which always runs on CPU.

## Publish

Needs a write token: `venv/bin/hf auth login`.

```bash
for m in elephant-1 joey-1; do
  cp graft.py systemone.jinja "$m-decision-GGUF/"
  venv/bin/hf upload "NiCr42/$m-decision-GGUF" "$m-decision-GGUF" .
done
```

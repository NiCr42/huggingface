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
venv/bin/hf download baselabs/joey-1 --revision 87eb48acc94c1ed7ebc7bff6c66ca326ce578bf9 --local-dir joey-1
venv/bin/python llama.cpp/convert_hf_to_gguf.py joey-1 --no-nextn --outtype q8_0 --outfile raw.gguf
venv/bin/python llama.cpp/convert_hf_to_gguf.py joey-1 --mmproj --outtype q8_0 --outfile joey-1-decision-GGUF/mmproj-joey-1-Q8_0.gguf
venv/bin/python graft.py raw.gguf joey-1-decision-GGUF/joey-1-Q8_0.gguf joey-1
```

`--no-nextn`: the checkpoint has no MTP tensors, although its config announces one layer. The quantizer prints "invalid value" warnings:
they come from near-zero rows (about 1e-37) of one tensor, and the resulting GGUF holds only finite values.

**elephant-1** (source revision `6494b79c`)

```bash
venv/bin/hf download waseigo/elephant-1-decision-GGUF --revision 6494b79c57cdac75edccf3661889975618175b3b --local-dir waseigo
venv/bin/python graft.py waseigo/elephant-1-Q4_K_M.gguf elephant-1-decision-GGUF/elephant-1-Q4_K_M.gguf
cp waseigo/elephant-1.mmproj-Q8_0.gguf elephant-1-decision-GGUF/mmproj-elephant-1-Q8_0.gguf
```

## Check

With `llama-server` running on one of the models (command in its card):

```bash
python3 check.py http://127.0.0.1:8080
```

It asks 12 public questions alone, then grouped, and prints how much the probabilities move. It fails if an obvious answer is wrong or if the
limit of 52 options changes.

## Publish

Needs a write token: `venv/bin/hf auth login`.

```bash
for m in elephant-1 joey-1; do
  cp graft.py systemone.jinja "$m-decision-GGUF/"
  venv/bin/hf upload "NiCr42/$m-decision-GGUF" "$m-decision-GGUF" .
done
```

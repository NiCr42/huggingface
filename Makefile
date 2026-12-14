# Rebuild the decision GGUF files from the original weights. Resumable: make skips every file that already exists,
# and each command writes to *.tmp then renames, so an interrupted run never leaves a partial file that looks valid.
#   make joey-1-Q8_0        one file        make joey-1       all the files of one model
#   make check-joey-1-Q8_0 GPU=Vulkan0      run check.py on one file (GPU: a name from llama-server --list-devices, empty for CPU)
#   make compare-joey-1-Q8_0 GPU=Vulkan0    run compare.py on one file, against the BF16 model (the BF16 always runs on CPU)
#     ARGS="-fa off"                        more llama-server options, for check and compare
SHELL   = /bin/bash
.SHELLFLAGS = -o pipefail -c
PY      = venv/bin/python
HF      = venv/bin/hf
CONV    = $(PY) llama.cpp/convert_hf_to_gguf.py
QUANT   = llama.cpp/build/bin/llama-quantize
IMATRIX = llama.cpp/build/bin/llama-imatrix
QUANTS  = Q8_0 Q6_K Q4_K_M Q4_K_S IQ4_XS
FORMATS = BF16 $(QUANTS)
MODELS  = joey-1 elephant-1
URL     = http://127.0.0.1:18080
OPTIONS = $(if $(GPU),--device $(GPU) -ngl 99,--device none) $(ARGS)
REV_joey-1 = 87eb48acc94c1ed7ebc7bff6c66ca326ce578bf9
REV_elephant-1 = 2e80345f1e41b2c1eaff8ae2538c0ac657210c44
# formats quantized with an importance matrix (docs/validation.md: it helps elephant-1, not joey-1)
WITH_IMATRIX_elephant-1 = Q4_K_M Q4_K_S IQ4_XS

.PHONY: $(MODELS) $(foreach m,$(MODELS),$(foreach q,$(FORMATS),$(m)-$(q) check-$(m)-$(q) compare-$(m)-$(q)))

# $(call serve,MODEL,SERVER OPTIONS,COMMAND): run a command against a llama-server that is stopped afterwards
define serve
@llama-server -m $(1) $(2) --ctx-size 16384 --batch-size 8192 --ubatch-size 8192 --host 127.0.0.1 --port $(lastword $(subst :, ,$(URL))) \
  >work/$(@F).log 2>&1 & \
pid=$$!; trap "kill $$pid 2>/dev/null; wait $$pid" EXIT; \
until curl -sf $(URL)/health >/dev/null; do kill -0 $$pid 2>/dev/null || { tail -5 work/$(@F).log; exit 1; }; sleep 1; done; \
kill -0 $$pid && $(3)
endef

work/calibration.txt: calibration.py systemone.jinja
	@mkdir -p work
	$(PY) calibration.py $@.tmp && mv $@.tmp $@

define model
$(1): $(foreach q,$(FORMATS),$(1)-$(q)) $(1)-decision-GGUF/mmproj-$(1)-Q8_0.gguf

$(1)/config.json:
	@test -n "$$(REV_$(1))" || { echo "REV_$(1) is empty: pin a revision of baselabs/$(1)"; exit 1; }
	$(HF) download baselabs/$(1) --revision $$(REV_$(1)) --local-dir $(1)

# --no-nextn: the checkpoints have no MTP tensors although their config announces one layer
work/$(1)-BF16.gguf: $(1)/config.json
	@mkdir -p work
	$(CONV) $(1) --no-nextn --outtype bf16 --outfile $$@.tmp && mv $$@.tmp $$@

# the reference answers of compare.py
work/$(1)-BF16.json: $(1)-decision-GGUF/$(1)-BF16.gguf compare.py
	$$(call serve,$$<,--parallel 1 --device none,python3 compare.py $(URL) $$@ --save)

$(1)-decision-GGUF/mmproj-$(1)-Q8_0.gguf: $(1)/config.json
	$(CONV) $(1) --mmproj --outtype q8_0 --outfile $$@.tmp && mv $$@.tmp $$@

# from the grafted BF16: the decision metadata turn the causal attention off
work/$(1).imatrix.gguf: $(1)-decision-GGUF/$(1)-BF16.gguf work/calibration.txt
	$(IMATRIX) -m $$< -f $$(word 2,$$^) --parse-special -c 512 -b 512 -ub 512 --device none --no-ppl -o $$@.tmp && mv $$@.tmp $$@

$(foreach q,$(QUANTS),
work/$(1)-$(q).gguf: work/$(1)-BF16.gguf $(if $(filter $(q),$(WITH_IMATRIX_$(1))),work/$(1).imatrix.gguf)
	$(QUANT) $$(if $$(word 2,$$^),--imatrix $$(word 2,$$^)) $$< $$@.tmp $(q) 2>&1 | $(PY) eta.py && mv $$@.tmp $$@
)
$(foreach q,$(FORMATS),
$(1)-decision-GGUF/$(1)-$(q).gguf: work/$(1)-$(q).gguf graft.py systemone.jinja
	$(PY) graft.py $$< $$@.tmp $(1) && mv $$@.tmp $$@

$(1)-$(q): $(1)-decision-GGUF/$(1)-$(q).gguf

check-$(1)-$(q): $(1)-decision-GGUF/$(1)-$(q).gguf $(1)-decision-GGUF/mmproj-$(1)-Q8_0.gguf
	$$(call serve,$$<,--mmproj $$(word 2,$$^) $$(OPTIONS),python3 check.py $(URL))

compare-$(1)-$(q): $(1)-decision-GGUF/$(1)-$(q).gguf work/$(1)-BF16.json
	$$(call serve,$$<,--parallel 1 $$(OPTIONS),python3 compare.py $(URL) $$(word 2,$$^))
)
endef
$(foreach m,$(MODELS),$(eval $(call model,$(m))))

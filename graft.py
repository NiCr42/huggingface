"""Add llama.cpp decision metadata to a plain qwen35 GGUF of elephant-1 or joey-1. Weights are copied unchanged.

    python graft.py SOURCE.gguf OUTPUT.gguf [NAME]      (needs: pip install gguf)
"""
import pathlib,sys
import gguf
from gguf import GGUFValueType as T
src,out,*name=sys.argv[1:]
template=(pathlib.Path(__file__).parent/'systemone.jinja').read_text()
r=gguf.GGUFReader(src); w=gguf.GGUFWriter(out,'qwen35')
assert r.fields['general.architecture'].contents()=='qwen35'
SKIP=('general.architecture','tokenizer.chat_templates','tokenizer.chat_template.systemone','qwen35.attention.causal')
for k,f in r.fields.items():
    if k.startswith(('GGUF.','qwen35.decision.')) or k in SKIP: continue
    w.add_key_value(k,name[0] if name and k=='general.name' else f.contents(),f.types[0],f.types[-1] if len(f.types)>1 else None)
w.add_chat_template([{'name':'systemone','template':template}])
w.add_key_value('qwen35.decision.type','openjev',T.STRING)
for q in('choice','score','noul'): w.add_key_value(f'qwen35.decision.temperature.{q}',1.0,T.FLOAT32)
w.add_key_value('qwen35.attention.causal',False,T.BOOL)
for t in r.tensors: w.add_tensor(t.name,t.data,raw_shape=t.data.shape,raw_dtype=t.tensor_type)
w.write_header_to_file(); w.write_kv_data_to_file(); w.write_tensors_to_file(); w.close()

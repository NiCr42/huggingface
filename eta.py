"""Show progress and time left for llama-quantize, which only prints "[ n/ total]".   llama-quantize ... 2>&1 | python eta.py"""
import re,sys,time
t0=time.time()
for line in sys.stdin:
    m=re.match(r'\[\s*(\d+)/\s*(\d+)\]',line)
    if not m:
        print('\r\x1b[K'+line,end='',file=sys.stderr); continue  # keep warnings readable
    n,total=int(m[1]),int(m[2]); el=time.time()-t0; left=int(el/n*(total-n))
    print(f'\r\x1b[K{n}/{total} tensors, {int(el)}s elapsed, ~{left//60}m{left%60:02d}s left',end='',file=sys.stderr,flush=True)
print(file=sys.stderr)

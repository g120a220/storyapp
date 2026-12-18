"""Show one batch of the plan, or what is still missing:  python3 tools/batch.py 3   |   python3 tools/batch.py"""
import sys
from common import *
P=plan();have=lambda r:os.path.exists(blt(int(r['n'])));text=lambda r:os.path.exists(src(int(r['n'])))
if len(sys.argv)>1:
    for r in P:
        if r['batch']==sys.argv[1]:print(('DONE ' if have(r) else 'TEXT ' if text(r) else 'TODO ')+' | '.join(f'{k}={v}' for k,v in r.items()))
    print('DONE = online. TEXT = the text is final: only make audio, do not rewrite it. TODO = nothing written yet.\nRead tools/RULES.md first.')
else:
    for b in sorted({int(r['batch']) for r in P}):
        R=[r for r in P if int(r['batch'])==b];print(b,f"語音 {sum(map(have,R))}/{len(R)}  文本 {sum(map(text,R))}/{len(R)}",f"第 {R[0]['n']}–{R[-1]['n']} 集",'、'.join(dict.fromkeys(r['tag'] for r in R)))

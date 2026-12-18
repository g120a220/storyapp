"""Check episode sources before making audio:  python3 tools/lint.py 13 14 15"""
import sys,re
from common import *
P={int(r['n']):r for r in plan()};SC={r['scene'] for r in P.values()}|{'面試','同事閒聊','開會討論','客戶與簡報','請人幫忙'}
# level: most words in a Wei line, most in anyone's line, total words
LV={1:(11,15,(190,300)),2:(18,26,(270,380)),3:(24,26,(320,430))}
bad=0
for n in map(int,sys.argv[1:]):
    E=[];W=[];e=load(src(n));L=e['lines'];R=e['review'];words=0;marks=0
    for k in('n','level','title','zh','scene','tags','grammar','intro','lines','review'):
        if not e.get(k):E.append('missing '+k)
    if e['n']!=n:E.append('n does not match the file name')
    if n in P and (e['scene']!=P[n]['scene'] or P[n]['tag'] not in e['tags']):E.append(f"scene/tag differ from plan: {P[n]['scene']} / {P[n]['tag']}")
    lv=e.get('level',2);wm,am,(lo,hi)=LV[lv]
    if n in P and lv!=int(P[n]['level']):E.append(f"level differs from plan: {P[n]['level']}")
    if n in P:
        want=set(P[n]['roles'].split(','));got={l['who'] for l in L}
        if want!=got:E.append(f'speakers {sorted(got)} differ from plan {sorted(want)}')
    if e['scene'] not in SC:E.append('unknown scene '+e['scene'])
    for i,l in enumerate(L):
        t,m=split(l['en']);w=len(t.split());words+=w;marks+=len(m)
        if l['who'] not in V:E.append(f"line {i}: no voice for {l['who']}")
        if not re.search('[\u4e00-\u9fff]',l.get('z','')):E.append(f'line {i}: no Chinese')
        if l['en'].count('*')%2:E.append(f'line {i}: unpaired *')
        if re.search(r'[()\[\]—…]',t):E.append(f'line {i}: brackets, dashes or ellipsis cannot be spoken: {t[:40]}')
        if w>am:E.append(f'line {i}: {w} words, max {am} at level {lv}')
        elif l['who']=='Wei' and w>wm:E.append(f'line {i}: Wei has {w} words, max {wm} at level {lv}') if w>wm+2 else W.append(f'line {i}: Wei has {w} words, aim for {wm}')
    if not 26<=len(L)<=36:E.append(f'{len(L)} lines, need 26-36')
    if not lo<=words<=hi:E.append(f'{words} words, need {lo}-{hi} at level {lv}')
    if marks<8:E.append(f'{marks} marked target phrases, need 8 or more')
    mine=sum(l['who']=='Wei' for l in L)
    if mine<10:E.append(f'Wei has {mine} lines, need 10 or more for shadowing')
    if len(R)!=4:E.append(f'{len(R)} review sentences, need 4')
    body=re.sub(r'\W+',' ',' '.join(split(l['en'])[0] for l in L)).lower()
    for r in R:
        if not all(r.get(k) for k in('zh','en','who','why')):E.append('review item incomplete')
        if re.sub(r'\W+',' ',r['en']).lower().strip() not in body:W.append('review sentence is not word for word in the dialogue: '+r['en'])
        if re.search('[A-Za-z]',r['zh']):E.append('review Chinese must not contain English letters: '+r['zh'])
        if len(r['en'].split())>14:W.append('review sentence is long: '+r['en'])
    print(f"{n}: level {lv}, {len(L)} lines, {words} words, {marks} marks, Wei {mine}",'OK' if not E else 'FIX');[print('   ERROR',x) for x in E];[print('   warn',x) for x in W];bad+=len(E)
sys.exit(bool(bad))

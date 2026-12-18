"""Text only, no audio:  python3 tools/publish.py --text 14 15 16
Put finished episodes online:  python3 tools/publish.py 13 14 15
Safe when several chats publish at once: it starts again from the newest version each time and retries."""
import sys,glob,shutil,subprocess,tempfile,time,random
from common import *
TXT='--text' in sys.argv;N=[int(x) for x in sys.argv[1:] if x!='--text'];assert N
def git(*a,ok=False):
    r=subprocess.run(['git','-C',ROOT,*a],capture_output=True,text=True)
    if r.returncode and not ok:sys.exit(r.stderr)
    return r
LN=['','A2–B1','B2–C1','C1–C2']
def page(b):
    """a readable page of one batch for the user to review on GitHub"""
    o=[f'# 第 {b} 批文本\n']
    for r in plan():
        if int(r['batch'])!=b or not os.path.exists(src(int(r['n']))):continue
        e=load(src(int(r['n'])));o.append(f"## 第 {e['n']} 集 {e['zh']}（{e['title']}）\n\n{LN[e['level']]}｜{e['scene']}｜{e['grammar']}\n\n| 誰 | 英文 | 中文 |\n|---|---|---|")
        o+= [f"| {l['who']} | {re.sub(r'[*]([^*]+)[*]',r'**\\1**',l['en'])} | {l['z']} |" for l in e['lines']]
        o.append('\n**複習句**\n');o+=[f"- {x['zh']} → {x['en']}（{x['why']}）" for x in e['review']];o.append('')
    os.makedirs(ROOT+'/texts',exist_ok=True);p=f'texts/batch-{b:02d}.md';open(f'{ROOT}/{p}','w',encoding='utf-8').write('\n'.join(o));return p
T=tempfile.mkdtemp();keep=[]
for n in N:
    assert load(src(n))['n']==n;ps=[f'episodes/{n:03d}.json']
    if not TXT:b=load(blt(n));ps+=[f'built/{n:03d}.json',b['ep']['f'],b['rv']['f']]
    for p in ps:
        os.makedirs(os.path.dirname(f'{T}/{p}'),exist_ok=True);shutil.copy(f'{ROOT}/{p}',f'{T}/{p}');keep.append(p)
for go in range(10):
    git('fetch','-q','--depth','1','origin','main');git('reset','-q','--hard','FETCH_HEAD')
    for p in keep:shutil.copy(f'{T}/{p}',f'{ROOT}/{p}')
    pg=[page(b) for b in sorted({int(r['batch']) for r in plan() if int(r['n']) in N})]
    if TXT:
        git('add',*keep,*pg);git('-c','user.name=Claude','-c','user.email=noreply@anthropic.com','commit','-qm',f'Texts {N}',ok=True)
        r=git('push','-q','origin','HEAD:main',ok=True)
        if not r.returncode:print('texts saved: '+' '.join('https://github.com/g120a220/storyapp/blob/main/'+p for p in pg));break
        print('another chat published first, trying again',flush=True);time.sleep(random.uniform(2,8));continue
    tracked=set(git('ls-files','built').stdout.split())|{p for p in keep if p.startswith('built/')}
    D=sorted((load(f'{ROOT}/{p}') for p in tracked),key=lambda e:e['n'])
    use={e[k]['f'] for e in D for k in('ep','rv')}
    for f in git('ls-files','audio').stdout.split():
        if f not in use:git('rm','-q','-f',f)
    for f in use:assert os.path.exists(f'{ROOT}/{f}'),f
    json.dump(D,open(ROOT+'/data.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    h=open(ROOT+'/index.html',encoding='utf-8').read();v=re.search(r"VER='(\d+)\.(\d+)\.(\d+)'",h);new=f'{v[1]}.{v[2]}.{int(v[3])+1}'
    open(ROOT+'/index.html','w',encoding='utf-8').write(h.replace(v[0],f"VER='{new}'"))
    old=load(ROOT+'/version.json')['log'];msg='新增或更新第 '+'、'.join(map(str,N))+f' 集（共 {len(D)} 集）'
    json.dump({'ver':new,'log':[msg]+old[:5]},open(ROOT+'/version.json','w',encoding='utf-8'),ensure_ascii=False)
    git('add','index.html','version.json','data.json',*keep,*pg);git('-c','user.name=Claude','-c','user.email=noreply@anthropic.com','commit','-qm',f'Episodes {N} (v{new})')
    r=git('push','-q','origin','HEAD:main',ok=True)
    if not r.returncode:print(f'online: v{new}, {len(D)} episodes');break
    print('another chat published first, trying again' if 'reject' in r.stderr or 'fetch first' in r.stderr else r.stderr[-300:],flush=True);time.sleep(random.uniform(2,8))
else:sys.exit('could not publish, nothing is lost: run the same command again')

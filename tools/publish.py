"""Put finished episodes online:  python3 tools/publish.py 13 14 15
Safe when several chats publish at once: it starts again from the newest version each time and retries."""
import sys,glob,shutil,subprocess,tempfile,time,random
from common import *
N=list(map(int,sys.argv[1:]));assert N
def git(*a,ok=False):
    r=subprocess.run(['git','-C',ROOT,*a],capture_output=True,text=True)
    if r.returncode and not ok:sys.exit(r.stderr)
    return r
T=tempfile.mkdtemp();keep=[]
for n in N:
    b=load(blt(n));assert load(src(n))['n']==n
    for p in(f'episodes/{n:03d}.json',f'built/{n:03d}.json',b['ep']['f'],b['rv']['f']):
        os.makedirs(os.path.dirname(f'{T}/{p}'),exist_ok=True);shutil.copy(f'{ROOT}/{p}',f'{T}/{p}');keep.append(p)
for go in range(10):
    git('fetch','-q','--depth','1','origin','main');git('reset','-q','--hard','origin/main')
    for p in keep:shutil.copy(f'{T}/{p}',f'{ROOT}/{p}')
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
    git('add','index.html','version.json','data.json',*keep);git('-c','user.name=Claude','-c','user.email=noreply@anthropic.com','commit','-qm',f'Episodes {N} (v{new})')
    r=git('push','-q','origin','HEAD:main',ok=True)
    if not r.returncode:print(f'online: v{new}, {len(D)} episodes');break
    print('another chat published first, trying again' if 'reject' in r.stderr or 'fetch first' in r.stderr else r.stderr[-300:],flush=True);time.sleep(random.uniform(2,8))
else:sys.exit('could not publish, nothing is lost: run the same command again')

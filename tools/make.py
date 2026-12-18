"""Make the audio, line timings and a pronunciation check:  python3 tools/make.py 13 14 15
Finished lines are cached, so after a small text fix only the changed lines are made again."""
import sys,glob,hashlib,subprocess,difflib,numpy as np,soundfile as sf
from common import *
from kokoro_onnx import Kokoro
from misaki import zh
from opencc import OpenCC
T2S=OpenCC('t2s');SR=24000;C='/tmp/story-cache/';os.makedirs(C,exist_ok=True)
k=Kokoro(MODELS+'/kokoro-v1.0.int8.onnx',MODELS+'/voices-v1.0.bin');G=zh.ZHG2P()
SAY=[('Hsinchu','Shinchoo'),('Taoyuan','Tao-ywen'),('slot-die','slot dye'),('FTIR','F.T.I.R.'),('GC','G.C.'),('8D','eight D')]
def trim(a):
    i=np.where(np.abs(a)>0.008)[0];return a[max(0,i[0]-900):i[-1]+1800] if len(i) else a
def cached(key,f):
    p=C+hashlib.md5(repr(key).encode()).hexdigest()+'.npy'
    if not os.path.exists(p):np.save(p,f())
    return np.load(p)
def en(t,who,sp=.95):
    for x,y in SAY:t=re.sub(r'\b'+re.escape(x)+r'\b',y,t)
    v=V[who];return cached((t,v,sp),lambda:trim(k.create(t,voice=v,speed=sp,lang='en-gb' if v[0]=='b' else 'en-us')[0]))
def cn(t):
    def f():
        p=G(T2S.convert(t));return trim(k.create(p[0] if isinstance(p,tuple) else p,voice='zf_xiaoxiao',speed=.95,is_phonemes=True)[0])
    return cached((t,'zh'),f)
sil=lambda s:np.zeros(int(SR*s),dtype=np.float32)
class Track:
    def __init__(s):s.p=[];s.t=0;s.l=[]
    def add(s,a,**m):
        if m:s.l.append(dict(s=round(s.t,2),e=round(s.t+len(a)/SR,2),**m))
        s.p.append(a);s.t+=len(a)/SR
    def save(s,name):
        a=np.concatenate(s.p);a=a*.85/max(1e-6,np.abs(a).max());w=f'/tmp/{name}.wav';sf.write(w,a,SR);o=f'/tmp/{name}.mp3'
        subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-af','loudnorm=I=-17:TP=-1.5','-ar','24000','-ac','1','-b:a','64k',o],check=True)
        b=open(o,'rb').read();f=f'audio/{name}-{hashlib.md5(b).hexdigest()[:8]}.mp3'
        for x in glob.glob(f'{ROOT}/audio/{name}-*.mp3'):os.remove(x)
        open(f'{ROOT}/{f}','wb').write(b);return dict(dur=round(s.t,1),lines=s.l,f=f,b=len(b))
asr={}
def hear(a,l):
    import sherpa_onnx
    if l not in asr:
        d=glob.glob(MODELS+'/sherpa-onnx-sense*')[0];asr[l]=sherpa_onnx.OfflineRecognizer.from_sense_voice(model=d+'/model.int8.onnx',tokens=d+'/tokens.txt',num_threads=2,language=l,use_itn=False)
    b=np.interp(np.arange(0,len(a),1.5),np.arange(len(a)),a).astype(np.float32)
    s=asr[l].create_stream();s.accept_waveform(16000,b);asr[l].decode_stream(s);return s.result.text
norm=lambda s:re.sub(r'\W','',T2S.convert(s).lower())
def check(n,t,a,l):
    o=hear(a,l);m=difflib.SequenceMatcher(None,norm(t),norm(o)).ratio()
    if m<(.7 if l=='zh' else .8):print(f'   {n} LISTEN {m:.2f} | {t} => {o}',flush=True)
for n in map(int,sys.argv[1:]):
    e=load(src(n));T=Track();T.add(sil(.4));a=cn(e['intro']);T.add(a,who='',en=e['intro']);T.add(sil(1));check(n,e['intro'],a,'zh')
    for l in e['lines']:
        t,m=split(l['en']);a=en(l.get('say') or t,l['who']);check(n,t,a,'en');T.add(a,**dict(who=l['who'],en=t,z=l['z'],**({'m':m} if m else {})));T.add(sil(.32))
    T.add(sil(1));ep=T.save(f'ep{n:03d}');R=Track();R.add(sil(.6))
    for r in e['review']:
        z=cn(r['zh']);check(n,r['zh'],z,'zh');R.add(z,who='中文',en=r['zh'],q=1);R.add(sil(4));R.add(en(r['en'],r['who'],.92),who=r['who'],en=r['en'],why=r['why']);R.add(sil(1.6))
    dump(dict(n=n,level=e['level'],title=e['title'],zh=e['zh'],grammar=e['grammar'],scene=e['scene'],tags=e['tags'],ep=ep,rv=R.save(f'rv{n:03d}')),blt(n))
    print(f"{n} done: {ep['dur']/60:.1f} min"+('  TOO LONG, cut some lines' if ep['dur']>170 else ''),flush=True)

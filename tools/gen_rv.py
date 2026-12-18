import re,json,sys,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from misaki import zh
from opencc import OpenCC
T2S=OpenCC('t2s'); SR=24000; D='/home/claude/tts/'
k=Kokoro(D+'kokoro-v1.0.int8.onnx',D+'voices-v1.0.bin'); G=zh.ZHG2P()
V={'Wei':'am_michael','Anna':'af_bella','Karin':'bf_emma','Marco':'am_fenrir','Priya':'af_heart','Kevin':'am_eric','Sarah':'af_sarah','Lars':'bm_george','Jake':'am_puck','Everyone':'am_michael'}
def trim(a):
    i=np.where(np.abs(a)>0.008)[0]; return a[max(0,i[0]-900):i[-1]+1800] if len(i) else a
def en(t,who,sp=0.95):
    a,_=k.create(t,voice=V[who],speed=sp,lang='en-gb' if V[who][0]=='b' else 'en-us'); return trim(a)
def cn(t):
    p=G(T2S.convert(t)); p=p[0] if isinstance(p,tuple) else p
    a,_=k.create(p,voice='zf_xiaoxiao',speed=0.95,is_phonemes=True); return trim(a)
sil=lambda s:np.zeros(int(SR*s),dtype=np.float32)
E={1:('The Elevator','電梯裡','現在簡單式 vs 現在進行式','這一集，注意現在簡單式，和現在進行式。',[
 ('我平常都騎機車來。','I usually come by scooter.','Wei','每天的習慣用現在簡單式。'),
 ('這裡冬天總是下很多雨。','It always rains a lot in winter.','Wei','常態用簡單式，主詞是 it，動詞要加 s：rains。'),
 ('凱琳正在等我們。',"Karin's waiting for us.",'Anna',"正在發生：is + waiting。's 就是 is，不能漏。"),
 ('我的英文不完美，但我想每天用它。',"My English isn't perfect, but I want to use it every day.",'Wei','perfect 是形容詞，前面要有 is。')]),
2:('First Day','第一天上班','現在完成式 vs 過去式','這一集，注意現在完成式，和過去式。',[
 ('我從來沒用過。',"I've never used one.",'Wei','到現在為止的經驗：have + never + used。'),
 ('我在這裡三年了。',"I've been here for three years.",'Priya','人還在這裡，用 have been + for。'),
 ('你在那裡待了多久？現在已經離開了。','How long were you there?','Priya','已經離開了，所以用過去式 were，不用 have been。'),
 ('我以前的公司，這些都沒有。',"My old company didn't have any of this.",'Wei',"過去的否定用 didn't，後面動詞回到原形 have。")]),
3:('Lunch','午餐','used to、比較級與最高級','這一集，注意以前常做的事，還有比較級。',[
 ('它比雞腿大，也比較便宜。',"It's bigger than the chicken, and it's cheaper too.",'Wei',"兩個形容詞前面都要有 is：it's bigger、it's cheaper。"),
 ('我以前很常出門。','I used to go out a lot.','Wei','以前常做、現在不做了：used to + 原形。'),
 ('我媽今天早上傳了一張照片給我。','My mother sent me a picture this morning.','Marco','this morning 已經過去，send 變 sent；單數 picture 前面要有 a。'),
 ('這是我這個月吃過最好吃的午餐。',"This is the best lunch I've had all month.",'Marco',"最高級 + 現在完成式：the best … I've had。")])}
from rev import R
E.update(R)
RAW=json.load(open(D+'raw.json'))
def clean(s): return re.sub(r'\s+',' ',re.sub(r'\([^)]*\)','',s)).strip()
def save(name,a):
    a=a*0.85/max(1e-6,np.abs(a).max()); sf.write(D+'out/x%s.wav'%name,a,SR)
    subprocess.run(['ffmpeg','-v','error','-y','-i',D+'out/x%s.wav'%name,'-af','loudnorm=I=-17:TP=-1.5','-ar','24000','-ac','1','-b:a','64k',D+'out/%s.mp3'%name],check=True)
RV='rv' in sys.argv
for n in map(int,[x for x in sys.argv[1:] if x!='rv']):
    title,zt,gr,intro,rev=E[n]
    L=[(w,x.replace('\x01','').replace('\x02','').split(': ',1)[1]) for w,x in RAW[str(n)]]
    parts=[];t=0;lines=[]
    def add(a,**m):
        global t
        if m: lines.append(dict(s=round(t,2),e=round(t+len(a)/SR,2),**m))
        parts.append(a); t+=len(a)/SR
    if RV: ed=json.load(open(D+'out/e%d.json'%n))['ep']
    else:
        add(sil(.4)); add(cn(intro),who='',en=intro); add(sil(1))
        for w,s in L:
            c=clean(s).lstrip('. —').strip(); spk=c.strip(' —').replace('Hsinchu','Shinchoo').replace('Sì, sì, va bene. Ciao, ciao.','See, see, vah behneh. Chow, chow.').replace('slot-die','slot dye').replace('8D','eight D').replace('H-C-7-2-4-0-B','H, C, seven, two, four, zero, B').replace('GC, FTIR','G.C., F.T.I.R.')
            add(en(spk,w),who=w,en=c); add(sil(.32))
        add(sil(1)); save('ep%02d'%n,np.concatenate(parts)); ed=dict(dur=round(t,1),lines=lines)
    parts=[];t=0;lines=[]
    add(sil(.6))
    for z,s,w,why in rev:
        add(cn(z),who='中文',en=z,q=1); add(sil(4)); add(en(s,w,.92),who=w,en=s,why=why); add(sil(1.6))
    save('rv%02d'%n,np.concatenate(parts))
    json.dump(dict(n=n,title=title,zh=zt,grammar=gr,ep=ed,rv=dict(dur=round(t,1),lines=lines)),open(D+'out/e%d.json'%n,'w'),ensure_ascii=False)
    print(n,ed['dur'],round(t,1),len(L),flush=True)

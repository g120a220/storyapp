import json,hashlib,glob,os,re
o='/home/claude/tts/out/';r='/home/claude/storyapp/';D=[];keep=set()
raw=json.load(open('raw.json'));Z={};n=None
for l in open('zh.txt'):
    l=l.strip()
    if l.startswith('#'): n=l[1:];Z[n]=[]
    elif l: Z[n].append(l)
S={1:'面試',2:'同事閒聊',3:'同事閒聊',4:'開會討論',5:'客戶與簡報',6:'開會討論',7:'請人幫忙',8:'客戶與簡報',9:'開會討論',10:'同事閒聊',11:'客戶與簡報',12:'同事閒聊'}
G={1:['現在式'],2:['現在完成式','過去式'],3:['比較級','過去式'],4:['過去式'],5:['過去式'],6:['推測'],7:['禮貌請求'],8:['被動語態'],9:['推測','條件句'],10:['轉述'],11:['條件句'],12:['未來式','關係子句']}
miss=0
for n in range(1,13):
    if not os.path.exists(o+f'e{n}.json'): continue
    e=json.load(open(o+f'e{n}.json')); L=e['ep']['lines'][1:]; R=raw[str(n)]; z=Z[str(n)]
    assert len(L)==len(R)==len(z),n
    for l,(w,x),c in zip(L,R,z):
        assert l['who']==w; l['z']=c
        m=[re.sub(r'\s+',' ',f).strip(' .') for f in re.findall('\x01(.*?)\x02',x)]; m=[f for f in m if len(f)>2]
        for f in m:
            if f not in l['en']: miss+=1; print('mark miss',n,f,'|',l['en'])
        if m: l['m']=m
    e['scene']=S[n];e['tags']=G[n]
    for k in('ep','rv'):
        b=open(o+f'{k}{n:02d}.mp3','rb').read();f=f'audio/{k}{n:02d}-{hashlib.md5(b).hexdigest()[:8]}.mp3'
        if not os.path.exists(r+f): open(r+f,'wb').write(b)
        e[k]['f']=f;e[k]['b']=len(b);keep.add(r+f)
    D.append(e)
for f in glob.glob(r+'audio/*'):
    if f not in keep: os.remove(f)
json.dump(D,open(r+'data.json','w'),ensure_ascii=False,separators=(',',':'));print(len(D),'eps',sum(len(l.get('m',[])) for e in D for l in e['ep']['lines']),'marks')

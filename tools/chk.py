import sherpa_onnx,glob,json,soundfile as sf,difflib,re,numpy as np
d=glob.glob('sherpa-onnx-sense*')[0]
def R(l): return sherpa_onnx.OfflineRecognizer.from_sense_voice(model=d+'/model.int8.onnx',tokens=d+'/tokens.txt',num_threads=2,language=l,use_itn=True)
r={'en':R('en'),'zh':R('zh')}
from opencc import OpenCC; S=OpenCC('t2s')
n=lambda s:re.sub(r'[^\w]','',S.convert(s).lower())
import sys
for k in map(int,sys.argv[1:]):
  e=json.load(open(f'out/e{k}.json'))
  for p,key in(('ep','ep'),('rv','rv')):
    a,sr=sf.read(f'out/x{p}{k:02d}.wav',dtype='float32')
    for l in e[key]['lines']:
      zh=bool(re.search('[\u4e00-\u9fff]',l['en'])); q=r['zh' if zh else 'en']
      s=q.create_stream(); s.accept_waveform(sr,a[int(l['s']*sr):int(l['e']*sr)]); q.decode_stream(s)
      o=s.result.text; m=difflib.SequenceMatcher(None,n(l['en']),n(o)).ratio()
      if m<.85 or zh: print(k,p,round(m,2),l['who'],'|',l['en'],'=>',o)

import os,re,json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS=os.environ.get('STORY_MODELS',os.path.expanduser('~/story-models'))
V=json.load(open(ROOT+'/tools/voices.json'))
src=lambda n:f'{ROOT}/episodes/{n:03d}.json'
blt=lambda n:f'{ROOT}/built/{n:03d}.json'
load=lambda p:json.load(open(p,encoding='utf-8'))
def dump(o,p): json.dump(o,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
def split(en): return en.replace('*',''),[m.strip(' .,!?') for m in re.findall(r'\*([^*]+)\*',en)]
def plan():
    rows=[l.rstrip('\n').split('\t') for l in open(ROOT+'/tools/plan.tsv',encoding='utf-8') if l.strip()]
    return [dict(zip(rows[0],r)) for r in rows[1:]]

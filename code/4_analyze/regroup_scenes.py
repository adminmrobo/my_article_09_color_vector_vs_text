# 장면 특징 구분(단순한 바탕 = 네 이미지 중 세 장 이상이 plain)과 표 10의 값
import os;ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+os.sep
import csv,json,re,collections,numpy as np
R=list(csv.DictReader(open(ROOT+'results/analyze/per_image.csv',encoding='utf-8-sig')))
old={r['scene']:r['group'] for r in R};D=collections.defaultdict(list)
for l in open(ROOT+'data/jobs_2x2.jsonl',encoding='utf-8'):
    j=json.loads(l)
    if j['cond']=='Non':D[j['scene']].append(re.search(r'Background: (.*?) ?Props:',j['prompt'])[1])
S=sorted(old);M={c:np.array([np.mean([float(r['w2_'+c]) for r in R if r['scene']==s]) for s in S]) for c in('Noff','T5off','V5off')}
def bm(d,s=20261226):b=d[np.random.default_rng(s).integers(0,len(d),(10000,len(d)))].mean(1);return '%+.3f [%+.3f, %+.3f]'%(d.mean(),*np.percentile(b,[2.5,97.5]))
rule={s for s in S if sum(bool(re.search(r'\bplain\b',t)) for t in D[s])>=3};print('plain 3장 이상',sorted(rule))
def show(n,g):
    print('==',n)
    for k in('단순한 바탕','배경','배경과 소품'):
        m=np.array([g[s]==k for s in S]);print(k,m.sum(),'T',bm((M['T5off']-M['Noff'])[m]),'V',bm((M['V5off']-M['Noff'])[m]))
show('처음',old);show('553만',{**old,'553':'배경'});n={**old,'553':'배경','540':'단순한 바탕'};assert {s for s in S if n[s]=='단순한 바탕'}==rule;show('규칙',n);show('규칙+568',{**n,'568':'단순한 바탕'});show('규칙-559',{k:v for k,v in {**n,'559':'x'}.items()})
json.dump(n,open(ROOT+'data/scene_groups.json','w'),ensure_ascii=False)

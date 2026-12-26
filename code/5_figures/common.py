# 그림에 함께 쓰는 자료 읽기와 배치 함수
import os;ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+os.sep
OUT=ROOT+'paper/figures/'
import csv,json,collections,cv2,numpy as np,matplotlib as mpl;mpl.use('Agg');import matplotlib.pyplot as plt
mpl.rcParams.update({'font.family':'Noto Sans CJK JP','text.color':'#0b0b0b'})
J=[json.loads(l) for l in open(ROOT+'data/jobs_2x2.jsonl',encoding='utf-8')]
G=collections.OrderedDict()
for j in J:G.setdefault(j['id'],{})[j['cond']]=j
ids=list(G);C=['Noff','T5off','V5off','Non','T5on','V5on']
W={r['key']:float(r['w2']) for r in csv.DictReader(open(ROOT+'results/score/scores.csv',encoding='utf-8-sig'))}
R=list(csv.DictReader(open(ROOT+'results/analyze/per_image.csv',encoding='utf-8-sig')));P={r['id']:r for r in R}
rd=lambda p:cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB);SH={}
def th(i,c,H=900):
    m=rd(ROOT+f'results/images/final/{c}_{i[4:]}.jpg');f=H/m.shape[0];return cv2.resize(m,None,fx=f,fy=f,interpolation=cv2.INTER_AREA)
def og(i,H=900):
    m=rd(ROOT+'data/'+G[i]['Noff']['original']);f=H/m.shape[0];return cv2.resize(m,None,fx=f,fy=f,interpolation=cv2.INTER_AREA)
N={'haru':1,'sia':2,'moa':3,'teacher':4};nm=lambda i:f"장면 {i[4:7]}·캐릭터 {N[i[8:]]}"
def put(f,b,m):
    a=f.add_axes(b);a.axis('off');a.imshow(m,interpolation='lanczos');a.set_anchor('N');a.add_patch(plt.Rectangle((-.5,-.5),m.shape[1],m.shape[0],fill=False,ec='#b5b4ae',lw=.5))
eff=lambda i:float(P[i]['w2_T5off'])-float(P[i]['w2_Noff'])
S=collections.defaultdict(list)
for i in ids:S[i[4:7]].append(i)
mean=lambda s:sum(map(eff,S[s]))/4;near=lambda s:min(S[s],key=lambda i:abs(eff(i)-mean(s)));order=sorted(S,key=mean)
WD=6.3
def grid(rows,left,out):
    H=.5+len(rows)*1.42;f=plt.figure(figsize=(WD,H));cw=.127;x0=.055;xs=[x0+k*(cw+.004)+(.01 if k else 0)+(.01 if k>3 else 0) for k in range(7)]
    for a,b,t in((1,3,'의상·배경의 색 낱말 없음'),(4,6,'의상·배경의 색 낱말 있음')):
        f.text((xs[a]+xs[b]+cw)/2,1-.12/H,t,ha='center',va='center',fontsize=8,weight='bold');f.add_artist(plt.Line2D([xs[a],xs[b]+cw],[1-.23/H]*2,color='#8a8984',lw=.6))
    for k in range(7):f.text(xs[k]+cw/2,1-.35/H,['원본','색상 정보 없음','텍스트','색상 벡터'][0 if k==0 else (k-1)%3+1],ha='center',va='center',fontsize=7.5)
    for r,i in enumerate(rows):
        y=1-(.46+r*1.42+1.18)/H
        f.text(.022,y+.6/H,left[r],rotation=90,ha='center',va='center',fontsize=7)
        for k,x in enumerate(xs):
            put(f,[x,y,cw,1.18/H],og(i) if k==0 else th(i,C[k-1]))
            if k:f.text(x+cw/2,y-.09/H,f'{W[C[k-1]+"_"+i[4:]]:.3f}',ha='center',va='center',fontsize=7.5,color='#52514e')
    f.savefig(OUT+out,dpi=400);plt.close(f)
def pairs(rows,lab,out,cond=('Noff','T5off','V5off'),num=None,nc=2):
    nr=-(-len(rows)//nc);H=.12+nr*1.62;f=plt.figure(figsize=(WD,H));gw=1/nc;cw=(gw-.03)/4
    for n,i in enumerate(rows):
        r,c=divmod(n,nc);X=c*gw+.012;y=1-(.05+r*1.62+.38+(1.02))/H
        f.text(X,1-(.05+r*1.62+.09)/H,lab(i),va='center',fontsize=7.5,weight='bold')
        for k in range(4):
            x=X+k*(cw+.003);f.text(x+cw/2,1-(.05+r*1.62+.27)/H,['원본','정보 없음','텍스트','색상 벡터'][k],ha='center',va='center',fontsize=7)
            put(f,[x,y,cw,1.02/H],og(i) if k==0 else th(i,cond[k-1]));t=num(i,k)
            if t:f.text(x+cw/2,y-.09/H,t,ha='center',va='center',fontsize=7,color='#52514e')
    f.savefig(OUT+out,dpi=400);plt.close(f)

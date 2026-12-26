# 그림 4, 8
import os;ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+os.sep
OUT=ROOT+'paper/figures/'
import csv,json,numpy as np,matplotlib as mpl;mpl.use('Agg');import matplotlib.pyplot as plt
mpl.rcParams.update({'font.family':'Noto Sans CJK JP','axes.unicode_minus':False,'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#8a8984','axes.linewidth':.7,'xtick.color':'#52514e','ytick.color':'#52514e','text.color':'#0b0b0b','axes.labelcolor':'#0b0b0b'})
T,V='#eb6834','#2a78d6'
R=list(csv.DictReader(open(ROOT+'results/analyze/per_image.csv',encoding='utf-8-sig')));S=sorted({x['scene'] for x in R});m=lambda c:np.array([np.mean([float(x['w2_'+c]) for x in R if x['scene']==s]) for s in S])
a,b=m('T5off')-m('Noff'),m('V5off')-m('Noff')
# 그림: 변동성
f,ax=plt.subplots(2,1,figsize=(6.3,3.5),sharex=True);bw=.02;E=np.arange(-.27,.2701,bw)
for x,d,c,k,n in((ax[0],a,T,'o','텍스트'),(ax[1],b,V,'s','색상 벡터')):
    i=np.digitize(d,E);mx=0
    for j in set(i):
        q=np.sort(d[i==j]);x.scatter([E[j-1]+bw/2]*len(q),np.arange(len(q))+.5,s=(24 if k=="o" else 15),c=c,marker=k,linewidths=0,zorder=3);mx=max(mx,len(q))
    x.axvline(0,color='#8a8984',lw=.8,zorder=1);x.set_ylim(0,19.5);x.set_yticks([0,5,10,15]);x.grid(axis='y',color='#e6e5e0',lw=.6);x.set_axisbelow(True);x.tick_params(length=0)
    M,sd=d.mean(),d.std(ddof=1);x.plot([M-sd,M+sd],[18]*2,color='#0b0b0b',lw=1.4);x.plot(M,18,'|',color='#0b0b0b',ms=8,mew=1.6)
    x.text(-.268,18,n,va='center',weight='bold',fontsize=10);x.text(.268,18,f'평균 {M:+.3f}'.replace('-','−')+f', 표준편차 {sd:.3f}',va='center',ha='right',color='#52514e')
ax[1].set_xlabel('색상 정보가 없을 때와 비교한 색 거리의 변화');f.supylabel('장면 수',fontsize=9);ax[1].text(-.268,-6.6,'← 원본에 가까워짐',color='#52514e',fontsize=8.5);ax[1].text(.268,-6.6,'원본에서 멀어짐 →',ha='right',color='#52514e',fontsize=8.5)
ax[1].set_xlim(-.275,.275);f.tight_layout(h_pad=.8);f.savefig(OUT+'fig04_variability.png',dpi=600);plt.close(f)
# 그림: 생성 과정
P={(r['cond'],r['step']):r for r in json.load(open(ROOT+'results/analyze/tables.json',encoding='utf-8'))['process'] if r['kind']=='vsN'}
f,ax=plt.subplots(figsize=(6.3,3.3));st=[3,6,10,15,25]
for c,co,k,ls,n in(('T5off',T,'o','-','텍스트 (색 낱말 없음)'),('V5off',V,'s','-','색상 벡터 (색 낱말 없음)'),('T5on',T,'o','--','텍스트 (색 낱말 있음)'),('V5on',V,'s','--','색상 벡터 (색 낱말 있음)')):
    y=np.array([P[c,s]['mean'] for s in st]);lo=np.array([P[c,s]['lo'] for s in st]);hi=np.array([P[c,s]['hi'] for s in st]);dx={'T5off':0,'V5off':-.12,'T5on':.12,'V5on':0}[c];x=np.array(st)+dx
    ax.errorbar(x,y,yerr=[y-lo,hi-y],color=co,lw=1.6,ls=ls,elinewidth=.8,marker=k,ms=5.5,mfc='white' if ls=='--' else co,mew=1.3,label=n)
ax.set_xticks(st);ax.set_xlim(0,26);ax.set_ylim(0,.2);ax.set_yticks([0,.05,.1,.15,.2]);ax.grid(axis='y',color='#e6e5e0',lw=.6);ax.set_axisbelow(True);ax.tick_params(length=0)
ax.set_xlabel('생성 단계 (전체 25단계)');ax.set_ylabel('색상 정보 없는 이미지와의 색 거리');ax.legend(ncol=2,frameon=False,loc='lower center',bbox_to_anchor=(.5,1),fontsize=8.5,handlelength=2.8)
f.tight_layout();f.savefig(OUT+'fig08_step_distance.png',dpi=600)

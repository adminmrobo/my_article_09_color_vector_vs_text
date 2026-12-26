# 그림 5
import os;ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+os.sep
OUT=ROOT+'paper/figures/'
import csv,cv2,numpy as np,matplotlib as mpl;mpl.use('Agg');import matplotlib.pyplot as plt
mpl.rcParams.update({'font.family':'Noto Sans CJK JP','text.color':'#0b0b0b'})
W={r['key']:float(r['w2']) for r in csv.DictReader(open(ROOT+'results/score/scores.csv',encoding='utf-8-sig'))}
C=['Noff','T5off','V5off','Non','T5on','V5on'];rd=lambda p:cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB)
w=6.3;x0=.004;cw=.1335;xs=[x0]+[x0+cw+.014+i*cw for i in range(3)]+[x0+4*cw+.028+i*cw for i in range(3)];pw=cw-.006
f=plt.figure(figsize=(w,3.55));ph=pw*w*1216/832/3.55
for r,(i,t) in enumerate((('545_moa','(가) 545'),('559_moa','(나) 559'))):
    y=.93-ph-.065-r*(ph+.115)
    for k,x in enumerate(xs):
        a=f.add_axes([x,y,pw,ph]);a.axis('off');a.set_anchor('N');m=rd(ROOT+f'data/original/src_{i}.webp') if k==0 else rd(ROOT+f'results/images/final/{C[k-1]}_{i}.jpg');h=1200
        m=cv2.resize(m,None,fx=h/m.shape[0],fy=h/m.shape[0],interpolation=cv2.INTER_AREA);a.imshow(m);a.add_patch(plt.Rectangle((0,0),m.shape[1]-1,m.shape[0]-1,fill=False,ec='#b5b4ae',lw=.5))
        f.text(x+pw/2,y-.012,t.split(' ',1)[0]+' 원본' if k==0 else f'{W[C[k-1]+"_"+i]:.3f}',ha='center',va='top',fontsize=7.5,color='#0b0b0b' if k==0 else '#52514e')
        if r==0 and k: f.text(x+pw/2,.892,['색상 정보 없음','텍스트','색상 벡터'][(k-1)%3],ha='center',va='center',fontsize=7.5)
for a,b,t in((1,3,'의상·배경의 색 낱말 없음'),(4,6,'의상·배경의 색 낱말 있음')):
    f.text((xs[a]+xs[b]+pw)/2,.965,t,ha='center',va='center',fontsize=8,weight='bold');f.add_artist(plt.Line2D([xs[a],xs[b]+pw],[.925]*2,color='#8a8984',lw=.6))
f.savefig(OUT+'fig05_extreme_scenes.png',dpi=600)

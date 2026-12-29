# 논문 페이지의 Fig. S1(stat3), S2(stat2), S3(stat1)
from page_stats import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,cv2
plt.rcParams.update({'font.family':'Noto Sans CJK JP','font.size':13,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#8a8984','text.color':'#0b0b0b','axes.labelcolor':'#0b0b0b','xtick.color':'#52514e','ytick.color':'#52514e','axes.unicode_minus':True})
T,V='#eb6834','#2a78d6'
def save(f,n):
    f.savefig(n+'.png',dpi=170,bbox_inches='tight',facecolor='white');a=cv2.imread(n+'.png');cv2.imwrite(ROOT+f'/assets/{n}.webp',a,[cv2.IMWRITE_WEBP_QUALITY,92]);plt.close(f)
f,a=plt.subplots(figsize=(8.6,4.6))
for x in(-.05,.05):a.axvline(x,color='#b5b4ae',lw=1,ls=(0,(4,3)))
for d,c,l,ls in((dT,T,'Text','-'),(dV,V,'Color vector',(0,(5,1.5)))):
    s=np.sort(d);a.step(np.r_[-.27,s,.23],np.r_[0,np.arange(1,50)/49,1],where='post',color=c,lw=2.2,ls=ls,label=l)
a.set(xlim=(-.27,.23),ylim=(0,1.02),xlabel='Change in Wasserstein distance, d  (← closer to original | farther →)',ylabel='F(t | f) = P(d ≤ t | f)');a.grid(axis='y',color='#e6e5e0',lw=.8);a.legend(frameon=False,loc='upper left')
a.text(-.053,.52,'−δ',ha='right',color='#52514e');a.text(.053,.3,'+δ',color='#52514e');save(f,'stat1')
f,a=plt.subplots(figsize=(6.6,6.2));L=(-.27,.23)
a.axhline(0,color='#b5b4ae',lw=1);a.axvline(0,color='#b5b4ae',lw=1);a.plot(L,L,color='#8a8984',lw=1,ls=(0,(4,3)))
for q,m,l in(('단순한 바탕','s','Plain (6)'),('배경','o','Background (18)'),('배경과 소품','^','Background with props (25)')):
    k=grp==q;a.scatter(dT[k],dV[k],marker=m,s=62,facecolor='white' if q=='단순한 바탕' else '#52514e' if q=='배경' else '#b5b4ae',edgecolor='#0b0b0b',lw=1,label=l,zorder=3)
a.set(xlim=L,ylim=L,aspect='equal',xlabel='Text: d',ylabel='Color vector: d');a.text(.2,.212,'equal effect',color='#52514e',ha='right',fontsize=11.5);a.legend(frameon=False,loc='upper left',fontsize=12);save(f,'stat2')
f,a=plt.subplots(figsize=(8.6,4.2));y=0;lab=[]
for h,off in(('H1',0),('H2',3.6)):
    for j,(n,X,s) in enumerate((('Wasserstein (primary)',W,-1),('Histogram intersection',H,1),('Person-area CIEDE2000',D,-1))):
        d=s*(X['V5off']-X['T5off']);d=d if h=='H1' else d-s*(X['V5on']-X['T5on']);m,lo,hi=dzci(d);y=-(off+j);a.plot([lo,hi],[y,y],color='#0b0b0b',lw=1.8);a.scatter([m],[y],s=70,marker='o' if j else 'D',color='#0b0b0b' if not j else 'white',edgecolor='#0b0b0b',zorder=3,lw=1.6);lab.append((y,f'{h}  {n}'));a.text(.72,y,f'{m:+.2f} [{lo:+.2f}, {hi:+.2f}]'.replace('-','−'),va='center',fontsize=12)
a.axvline(0,color='#8a8984',lw=1);a.set(xlim=(-.9,.7),yticks=[q[0] for q in lab],xlabel='Standardized effect, dz (95% bootstrap interval)');a.set_yticklabels([q[1] for q in lab],color='#0b0b0b');a.tick_params(axis='y',length=0);a.spines['left'].set_visible(False);a.set_ylim(-6.1,.6);save(f,'stat3')

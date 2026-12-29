# 논문 페이지의 Fig. S1(stat4), S5(stat5), S6(stat6)
from page_change import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,cv2
from matplotlib.patches import FancyBboxPatch as Bx
plt.rcParams.update({'font.family':'Noto Sans CJK JP','font.size':13,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#8a8984'})
T,V,K='#eb6834','#2a78d6','#52514e'
def save(f,n,w=1700):
    f.savefig(n+'.png',dpi=190,bbox_inches='tight',facecolor='white');a=cv2.imread(n+'.png');a=cv2.resize(a,(w,a.shape[0]*w//a.shape[1]),interpolation=cv2.INTER_AREA) if a.shape[1]>w else a;cv2.imwrite(ROOT+f'/assets/{n}.webp',a,[cv2.IMWRITE_WEBP_QUALITY,88]);plt.close(f)
# S4 pipeline
f,a=plt.subplots(figsize=(12.5,3.7));a.set(xlim=(0,110),ylim=(0,35));a.axis('off')
def box(x,y,w,h,t,s='',ec='#8a8984',lw=1.4,fc='white'):
    a.add_patch(Bx((x,y),w,h,boxstyle='round,pad=0,rounding_size=1',ec=ec,fc=fc,lw=lw));a.text(x+w/2,y+h/2+(1.7 if s else 0),t,ha='center',va='center',fontsize=12.5,weight='bold');s and a.text(x+w/2,y+h/2-2.6,s,ha='center',va='center',fontsize=11,color=K)
def ar(x,y,u,v):a.annotate('',(u,v),(x,y),arrowprops=dict(arrowstyle='-|>',color='#0b0b0b',lw=1.5))
box(0,21,25,11,'Prompt  b, w, q','differs by condition',ec='#0b0b0b',lw=2.6,fc='#f1f1ee');box(0,4,25,11,'Noise z, references r','same for all six')
box(34,10,23,16,'Generator × 25 steps','branches arise here',ec='#0b0b0b',lw=2.6,fc='#f1f1ee');box(65,10,18,16,'Latent','52 × 76 × 64');box(91,10,19,16,'VAE decoder','same for all six')
ar(25.3,26.5,33.6,21);ar(25.3,9.5,33.6,15);ar(57.3,18,64.6,18);ar(83.3,18,90.6,18);a.text(100.5,5.5,'image 832 × 1216 × 3',ha='center',fontsize=11,color=K);save(f,'stat4')
# S5 branching
rd=lambda p:cv2.imread(p)[:,:,::-1]
q={r['id']:r for r in Q}['src_554_haru'];ST=(3,6,10,15,25);yy={'T5off':2,'Noff':1,'V5off':0};col={'T5off':T,'Noff':K,'V5off':V};nm={'T5off':'Text','Noff':'None','V5off':'Color vector'}
f=plt.figure(figsize=(12,8.6));bg=f.add_axes([0,0,1,1]);bg.set(xlim=(0,1),ylim=(0,1));bg.axis('off')
X=[.27,.415,.56,.705,.85];w,h=.115,.235;Y=lambda c:.05+yy[c]*.305
z=f.add_axes([.02,Y('Noff')+.03,.085,.17]);z.imshow(np.random.default_rng(0).integers(90,235,(38,26,3)),aspect='auto');z.axis('off');bg.text(.0625,Y('Noff')+.012,'same noise z\n(illustration)',ha='center',va='top',fontsize=11.5,color=K)
for c in yy:
    y=Y(c)+h/2+.0;ls=(0,(4,3));bg.plot([.108,.17],[Y('Noff')+h/2,y],color=col[c],lw=2.6,ls=ls);bg.plot([.17,X[0]],[y,y],color=col[c],lw=2.6,ls=ls);bg.plot([X[0],X[-1]+w],[y,y],color=col[c],lw=2.6);bg.text(.172,y+.014,nm[c],ha='left',fontsize=13.5,weight='bold')
    for x,s in zip(X,ST):
        p=ROOT+(f'/results/images/mid/{c}_554_haru_s{s:02d}.webp' if s<25 else f'/results/images/final/{c}_554_haru.jpg');e=f.add_axes([x+.02,Y(c),w-.01,h]);e.imshow(rd(p));e.set(xticks=[],yticks=[]);[v.set(visible=True,color=col[c],lw=1.6) for v in e.spines.values()]
        if c!='Noff':bg.text(x+.0725,Y(c)-.026,f"{q['vsN'][str(s)][c]:.3f}",ha='center',fontsize=12.5)
for x,s in zip(X,ST):bg.text(x+.0725,.925,f'Step {s}'+(' (final)' if s==25 else ''),ha='center',fontsize=13.5,weight='bold')
bg.text(.2,.925,'Steps 1–2\nnot saved',ha='center',va='center',fontsize=11.5,color=K);save(f,'stat5')
# S6
f,a=plt.subplots(figsize=(8.6,4.6))
for c,k,l in(('T5off',T,'Text'),('V5off',V,'Color vector')):
    m='o' if k==T else 's';b=[by('vsN',s,c).mean() for s in ST];o=[by('own',s,c).mean() for s in ST[:-1]]+[0]
    a.plot(ST,b,color=k,lw=2.2,marker=m,ms=8,label=f'{l}: gap from "None" branch');a.plot(ST,o,color=k,lw=1.8,ls=(0,(4,2)),marker=m,ms=7,mfc='white',label=f'{l}: distance to own final image')
a.set(xticks=ST,ylim=(-.004,.2),xlabel='Generation step (25 in total)',ylabel='Wasserstein distance');a.grid(axis='y',color='#e6e5e0',lw=.8);a.legend(frameon=False,ncol=2,fontsize=11,loc='upper center');save(f,'stat6')

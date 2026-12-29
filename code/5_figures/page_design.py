# 논문 페이지의 설계도, 장면 개요, 캐릭터 그림(현재 폴더에 PNG로 저장)
from common import *
from matplotlib.patches import FancyBboxPatch as B
f=plt.figure(figsize=(12,6.7));a=f.add_axes([0,0,1,1]);a.set(xlim=(0,120),ylim=(0,67));a.axis('off');K='#52514e'
def box(x,y,w,h,ec,ls='-',fc='white',lw=2):a.add_patch(B((x,y),w,h,boxstyle='round,pad=0,rounding_size=1',ec=ec,fc=fc,lw=lw,ls=ls))
def im(p,x,y,w,h,t=None,ec='#b5b4ae'):
    e=f.add_axes([x/120,y/67,w/120,h/67]);e.imshow(rd(p) if isinstance(p,str) else p);e.set(xticks=[],yticks=[]);[s.set(color=ec,lw=1) for s in e.spines.values()]
    if t:a.text(x+w/2,y-1.5,t,ha='center',va='center',fontsize=10,color=K)
def tag(x,y,t,s,c):a.text(x,y,t,fontsize=13,weight='bold',va='center');a.text(x,y-2.6,s,fontsize=10.5,color=c,va='center')
D=ROOT+'data/';i='src_554_haru'
box(1,46.5,47,19.5,'#0b0b0b');tag(2.5,63.6,'Character references r','same for all six conditions',K)
im(D+'refs/chars/haru_face.png',3,49.3,9.6,9.6,'face');im(D+G[i]['Noff']['refs'][1],14,49.3,7,9.6,'proportions');im(D+'refs/pose/'+i+'.png',22.5,49.3,7,9.6,'pose')
a.text(31.2,57,'ID01',fontsize=13,weight='bold');a.text(31.2,51.3,'face and hair, body\nratio, 17 keypoints',fontsize=10.5,color=K,linespacing=1.4)
box(1,25.5,47,19,'#0b0b0b');tag(2.5,42.2,'Scene description b','same for all six conditions',K)
a.text(3,32.2,'Camera: head to mid-thigh, eye level, front\nPose: standing, one arm raised\nOutfit: coat, scarf, skirt, stockings\nBackground: snowy park, street lamps',fontsize=10.8,va='center',linespacing=1.5)
box(1,1,47,22.5,'#2a78d6',ls=(0,(4,2)));tag(2.5,21.1,'Color information q × color words w','differs: N, T, V × off, on','#1f5fae')
P=json.load(open(D+'palette.json'))[i]
for n in range(5):
    y=12.9-n*2.65;a.add_patch(plt.Rectangle((3,y),3.4,2.1,fc=P['hex'][n],ec='#b5b4ae',lw=.5))
import re;fr=[x for x in re.findall(r'\((about [^)]*)\)',next(q for q in G[i]['T5off']['prompt'].split('\n') if q.startswith('Color palette')))][:5]
a.text(7.6,16.4,'T: text',fontsize=10.5,weight='bold',va='center');a.text(35.2,16.4,'V: color vector',fontsize=10.5,weight='bold',va='center')
for n in range(5):
    y=13.95-n*2.65;a.text(7.6,y,f"{P['names'][n]} ({fr[n]})",fontsize=10.2,va='center');a.text(35.2,y,f"{P['hex'][n]} {round(P['share'][n]*100)}%",fontsize=10.2,va='center')
box(56,25,18.5,18,'#1d2329',fc='#1d2329');a.text(65.2,38.8,'Qwen-Image-2.1',color='white',ha='center',va='center',fontsize=13,weight='bold');a.text(65.2,31.5,'same seed z\n25 steps\nsame VAE',color='white',ha='center',va='center',fontsize=11,linespacing=1.6)
for y,v,c in((56,39.5,'#8a8984'),(35,34.5,'#8a8984'),(12,29,'#2a78d6')):a.annotate('',(55.7,v),(48.4,y),arrowprops=dict(arrowstyle='-|>',color=c,lw=2.2,connectionstyle='arc3,rad=0'))
a.annotate('',(82.5,34),(74.8,34),arrowprops=dict(arrowstyle='-|>',color='#8a8984',lw=2.2))
for r,(w,cs) in enumerate((('off',C[:3]),('on',C[3:]))):
    y=39.5-r*28;a.text(83.4,y+22,f'Color words {w}',fontsize=11.5,weight='bold',va='center')
    for k,c in enumerate(cs):im(th(i,c),83.4+k*12.2,y+3.2,11.4,11.4*1216/832,['N','T','V'][k]+f'-{w}')
f.savefig('design.png',dpi=170);plt.close(f)
# scene overview + composition
SC=sorted(S);W4=['haru','sia','moa','teacher'];nc=10;f=plt.figure(figsize=(12,9.6));cw=.1;h=.187
for n,s in enumerate(SC):
    r,c=divmod(n,nc);k=n%4;e=f.add_axes([c*cw+.004,1-(r+1)*.2+.017,cw-.008,h-.006]);e.axis('off');e.imshow(og(f'src_{s}_{W4[k]}',420));e.set_anchor('S');f.text(c*cw+.05,1-(r+1)*.2+.007,f'{s} · ID0{k+1}',ha='center',va='center',fontsize=10.5,color=K)
f.savefig('scenes.png',dpi=150);plt.close(f)
f=plt.figure(figsize=(12,2.7))
for k,w in enumerate(W4):
    e=f.add_axes([.008+k*.25,.13,.115,.85]);e.axis('off');e.imshow(rd(D+f'refs/chars/{w}_face.png'));e.set_anchor('C')
    e=f.add_axes([.127+k*.25,.13,.115,.85]);e.axis('off');e.imshow(og(f'src_572_{w}'));e.set_anchor('C');f.text(.125+k*.25,.02,f'ID0{k+1}',ha='center',fontsize=15,weight='bold')
f.savefig('chars.png',dpi=140)

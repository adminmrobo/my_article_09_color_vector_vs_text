# 그림 3, 6, 7, 9, 10
from common import *
rk=(5,15,25,35,45);rows=[near(order[k-1]) for k in rk]
grid(rows,[f'{k}번째\n{nm(i)}' for k,i in zip(rk,rows)],'fig06_ranked_scenes.png')
GN=json.load(open(ROOT+'data/scene_groups.json'));sim=[near(s) for s in sorted(S) if GN[s]=='단순한 바탕'];pairs(sim,nm,'fig10_plain_scenes.png',num=lambda i,k:f'{W[C[k-1]+"_"+i[4:]]:.3f}' if k else '')
ok=lambda i,c:float(P[i]['oks_'+c]);po=sorted(ids,key=lambda i:ok(i,'T5off')+ok(i,'V5off'))[:4]
pairs(po,nm,'fig07_pose.png',num=lambda i,k:'' if k<2 else f'{ok(i,C[k-1]):.2f}')
print(rows,sim,po)
# 자료 그림
i='src_545_haru';j=G[i];f=plt.figure(figsize=(WD,1.75));H=1.75
rf=j['Noff']['refs'];im=[og(i)]+[rd(ROOT+'data/'+p) for p in rf];x=.0;lab=['(가) 원본','(나) 얼굴','(다) 신체 비율','(라) 포즈']
for k,(m,l) in enumerate(zip(im,lab)):
    put(f,[.005+k*.137,.17,.13,.71],m);f.text(.005+k*.137+.065,.94,l,ha='center',va='center',fontsize=7.5)
f.text(.005+.137*2.5-.003+.0,.04,'모든 조건에 같게 적용한 참고 그림',ha='center',fontsize=7.5,color='#52514e');f.add_artist(plt.Line2D([.142,.546],[.135]*2,color='#8a8984',lw=.6))
p=json.load(open(ROOT+'data/palette.json',encoding='utf-8'))[i];ci=j['V5off']['color_index'];print(ci,[(p['hex'][q],p['names'][q],p['share'][q]) for q in ci])
f.text(.775,.94,'(마) 추출한 색과 입력 형식',ha='center',va='center',fontsize=7.5);f.text(.665,.85,'텍스트',ha='center',fontsize=7.5,weight='bold');f.text(.93,.85,'색상 벡터',ha='center',fontsize=7.5,weight='bold')
for n,q in enumerate(ci):
    y=.70-n*.155;f.add_artist(plt.Rectangle((.565,y),.045,.125,color=p['hex'][q],transform=f.transFigure));f.text(.625,y+.06,p['names'][q],va='center',fontsize=7);f.text(.865,y+.06,f"{p['hex'][q]}  {round(p['share'][q]*100)}%",va='center',fontsize=7)
f.savefig(OUT+'fig03_input_example.png',dpi=400)
import re;print(re.findall(r'[^\n]*(?:olor|alette)[^\n]*',j['T5off']['prompt'])[-2:],re.findall(r'[^\n]*(?:olor|alette)[^\n]*',j['V5off']['prompt'])[-2:])

# 생성 과정
def proc(rows,out):
    ST=[3,6,10,15];H=.24+len(rows)*(3*1.13+.2);f=plt.figure(figsize=(5.4,H));cw=.142;x0=.165;xs=[0]+[x0+k*(cw+.004) for k in range(5)]
    for k,t in enumerate(['원본']+[f'{q}단계' for q in ST]+['25단계(완성)']):f.text(xs[k]+cw/2,1-.12/H,t,ha='center',va='center',fontsize=7.5,weight='bold')
    for r,i in enumerate(rows):
        top=.26+r*(3*1.13+.2);put(f,[xs[0],1-(top+1.1)/H,cw,1.1/H],og(i));f.text(xs[0]+cw/2,1-(top+1.24)/H,nm(i),ha='center',va='center',fontsize=7)
        for g,c in enumerate(C[:3]):
            y=1-(top+g*1.13+1.1)/H;f.text(.985-.13+.0,0,'')
            for k,q in enumerate(ST+[25]):put(f,[xs[k+1],y,cw,1.1/H],rd(ROOT+f'results/images/mid/{c}_{i[4:]}_s{q:02d}.webp') if q<25 else th(i,c))
            f.text(xs[5]+cw+.012,y+.55/H,['색상 정보 없음','텍스트','색상 벡터'][g],rotation=270,ha='left',va='center',fontsize=7.5)
    f.savefig(OUT+out,dpi=400);plt.close(f)
proc([rows[0],rows[-1]],'fig09_step_images.png')

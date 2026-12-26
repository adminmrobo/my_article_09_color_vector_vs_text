# 그림 1, 2
from common import *
GN=json.load(open(ROOT+'data/scene_groups.json'));PAL=json.load(open(ROOT+'data/palette.json',encoding='utf-8'));WHO=['haru','sia','moa','teacher'];SC=sorted(S)
# 49장면
nc=10;nr=5;ch=.99;H=nr*(ch+.14)+.02;f=plt.figure(figsize=(WD,H));cw=1/nc
for n,s in enumerate(SC):
    r,c=divmod(n,nc);i=f'src_{s}_{WHO[n%4]}';m=og(i,600);put(f,[c*cw+.003,1-(r*(ch+.14)+ch)/H,cw-.006,(ch-.01)/H],m)
    f.text(c*cw+cw/2,1-(r*(ch+.14)+ch+.055)/H,s,ha='center',va='center',fontsize=6.5)
f.savefig(OUT+'fig01_all_scenes.png',dpi=400);plt.close(f)
# 표본
sm=['576','545','570'];H=.22+3*1.62;f=plt.figure(figsize=(WD,H));cw=.142
for k in range(4):f.text(.055+k*(cw+.005)+cw/2,1-.1/H,f'캐릭터 {k+1}',ha='center',va='center',fontsize=7.5,weight='bold')
f.text(.83,1-.1/H,'추출한 다섯 색과 면적 비율(캐릭터 1)',ha='center',va='center',fontsize=7.5,weight='bold')
for r,s in enumerate(sm):
    top=.22+r*1.62;f.text(.022,1-(top+.68)/H,f'장면 {s}\n{GN[s]}',rotation=90,ha='center',va='center',fontsize=7)
    for k,w in enumerate(WHO):put(f,[.055+k*(cw+.005),1-(top+1.36)/H,cw,1.34/H],og(f'src_{s}_{w}'))
    p=PAL[f'src_{s}_haru']
    for q in range(5):
        y=1-(top+.02+q*.27+.22)/H;f.add_artist(plt.Rectangle((.665,y),.05,.22/H,color=p['hex'][q],transform=f.transFigure));f.text(.725,y+.11/H,f"{p['hex'][q]}  {round(p['share'][q]*100)}%",va='center',fontsize=6.8);f.text(.862,y+.11/H,p['names'][q],va='center',fontsize=6.8)
    print(s,[(w,PAL[f'src_{s}_{w}']['sat'],PAL[f'src_{s}_{w}']['bright'],PAL[f'src_{s}_{w}']['contrast']) for w in WHO])
f.savefig(OUT+'fig02_samples.png',dpi=400);plt.close(f)
D=json.load(open(ROOT+'data/reading/descriptions.json'))
for s in sm:print(D[f'src_{s}_haru'])
cj=json.load(open(ROOT+'data/camera.json'));print([cj[s] for s in sm])

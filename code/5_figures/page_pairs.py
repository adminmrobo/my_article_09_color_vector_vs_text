# 논문 Fig. 9, 10: 같은 색상 목록을 텍스트와 색상 벡터로 적었을 때의 비교(색 낱말 없음)
import os,sys,csv,json,cv2,matplotlib as mpl;mpl.use('Agg');import matplotlib.pyplot as plt
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+os.sep
OUT=sys.argv[1] if len(sys.argv)>1 else ROOT+'paper/figures/'
mpl.rcParams.update({'font.family':['Noto Sans CJK JP'],'text.color':'#0b0b0b'})
P={r['id']:r for r in csv.DictReader(open(ROOT+'results/analyze/per_image.csv',encoding='utf-8-sig'))}
Q={r['id']:r for r in map(json.loads,open(ROOT+'results/analyze/colors.jsonl'))}
PAL=json.load(open(ROOT+'data/palette.json',encoding='utf-8'))
CI={j['id']:j['color_index'] for j in map(json.loads,open(ROOT+'data/jobs_2x2.jsonl',encoding='utf-8')) if j['cond']=='V5off'}
rd=lambda p:cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB)
N={'haru':1,'sia':2,'moa':3,'teacher':4};OR='#c9501c';BL='#1f62b5'
def draw(rows,out):
    w=6.3;iw=1.14;ih=iw*1216/832;ow=1.06;rh=ih+.62;top=.34;H=top+len(rows)*rh-.08
    xo=.02;xl=xo+ow+.10;lw=1.55;xi=[xl+lw+.06+k*(iw+.06) for k in range(3)]
    w=xi[2]+iw+.02;f=plt.figure(figsize=(w,H));X=lambda v:v/w;Y=lambda v:1-v/H
    def im(x,y,ww,hh,p):
        m=rd(p);s=1000/m.shape[0];m=cv2.resize(m,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
        a=f.add_axes([X(x),Y(y+hh),ww/w,hh/H]);a.axis('off');a.set_anchor('N');a.imshow(m);a.add_patch(plt.Rectangle((0,0),m.shape[1]-1,m.shape[0]-1,fill=False,ec='#b5b4ae',lw=.5))
    T=lambda x,y,t,**k:f.text(X(x),Y(y),t,**{'va':'center','fontsize':7,**k})
    for x,t,c in((xo+ow/2,'Original','#0b0b0b'),(xl+lw/2,'Color list from the original','#0b0b0b'),(xi[0]+iw/2,'No color list','#0b0b0b'),(xi[1]+iw/2,'As text',OR),(xi[2]+iw/2,'As color vector',BL)):T(x,.13,t,ha='center',weight='bold',color=c,fontsize=7.5)
    for r,(lab,i) in enumerate(rows):
        y=top+r*rh;k=i[4:];p=PAL[i]
        im(xo,y,ow,ih,ROOT+f'data/original/{i}.webp');T(xo+ow/2,y+ih+.10,lab,ha='center');T(xo+ow/2,y+ih+.25,f'Scene {k[:3]}, ID0{N[k[4:]]}',ha='center')
        T(xl+.24,y+.07,'text',color=OR,fontsize=6.5);T(xl+lw,y+.07,'color vector',color=BL,ha='right',fontsize=6.5)
        for n,q in enumerate(CI[i]):
            yy=y+.18+n*.285;f.add_artist(plt.Rectangle((X(xl),Y(yy+.2)),.19/w,.2/H,fc=p['hex'][q],ec='#b5b4ae',lw=.5,transform=f.transFigure))
            T(xl+.24,yy+.055,p['names'][q],fontsize=6.2);T(xl+lw,yy+.165,f"{p['hex'][q]} {round(p['share'][q]*100)}%",ha='right',fontsize=6.2)
        T(xl+lw,y+ih+.10,'Distance to original',ha='right');T(xl+lw,y+ih+.25,'Amount of change',ha='right')
        d0=float(P[i]['w2_Noff'])
        for g,c in enumerate(('Noff','T5off','V5off')):
            im(xi[g],y,iw,ih,ROOT+f'results/images/final/{c}_{k}.jpg');d=float(P[i]['w2_'+c]);co=['#0b0b0b',OR,BL][g]
            T(xi[g]+iw/2,y+ih+.10,f'{d:.3f}'+(f' ({d-d0:+.3f})'.replace('-','−') if g else ''),ha='center')
            T(xi[g]+iw/2,y+ih+.25,f"{Q[i]['vsN']['25'][c]:.3f}" if g else '–',ha='center',color=co,weight='bold' if g else 'normal')
        if r<len(rows)-1:f.add_artist(plt.Line2D([X(xo),X(w-.02)],[Y(y+rh-.14)]*2,color='#dddcd6',lw=.6))
    f.savefig(out,dpi=400);plt.close(f)
draw([('(a)','src_545_moa'),('(b)','src_559_moa')],OUT+'fig05_extreme_scenes.png')
draw([('(a) Rank 5','src_535_teacher'),('(b) Rank 25','src_590_sia'),('(c) Rank 45','src_554_haru')],OUT+'fig06_ranked_scenes.png')

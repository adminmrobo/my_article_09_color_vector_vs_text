# 논문 페이지의 효과 분포, 조건부확률, 표준화 효과크기 계산
import os
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import csv,json,numpy as np,collections
from scipy import stats as S
R=list(csv.DictReader(open(ROOT+'/results/score/scores.csv',encoding='utf-8-sig')))
G=json.load(open(ROOT+'/data/scene_groups.json'))
C=['Noff','T5off','V5off','Non','T5on','V5on'];sc=sorted({r['scene'] for r in R})
def M(k):
    d=collections.defaultdict(list)
    for r in R:d[r['scene'],r['cond']].append(float(r[k]))
    assert all(len(v)==4 for v in d.values());return {c:np.array([np.mean(d[s,c]) for s in sc]) for c in C}
W,H,D=M('w2'),M('hist'),M('de00')
dT,dV=W['T5off']-W['Noff'],W['V5off']-W['Noff'];eT,eV=W['T5on']-W['Non'],W['V5on']-W['Non']
g=np.random.default_rng(20261226).integers(0,49,(10000,49))
dz=lambda d:d.mean()/d.std(ddof=1)
def dzci(d):b=d[g];b=b.mean(1)/b.std(1,ddof=1);return dz(d),*np.percentile(b,[2.5,97.5])
grp=np.array([G[s] for s in sc])
def wil(k,n,z=1.959964):p=k/n;c=(p+z*z/2/n)/(1+z*z/n);h=z*np.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n);return c-h,c+h
def cp(d,t=.05):return int((d<=-t).sum()),int((abs(d)<t).sum()),int((d>=t).sum())
if __name__=='__main__':
    for n,d in(('T off',dT),('V off',dV),('T on',eT),('V on',eV)):
        k=cp(d);print(n,'mean %.4f sd %.4f med %.4f IQR %.4f range %.3f %.3f skew %.2f'%(d.mean(),d.std(ddof=1),np.median(d),S.iqr(d),d.min(),d.max(),S.skew(d)),k,['%.3f [%.3f,%.3f]'%(x/49,*wil(x,49)) for x in k],'closer',(d<0).sum())
    for q in('단순한 바탕','배경','배경과 소품'):
        m=grp==q;print(q,m.sum(),'T',cp(dT[m]),'V',cp(dV[m]))
    print('r pearson/spearman',S.pearsonr(dT,dV)[0],S.spearmanr(dT,dV)[0])
    A,B=abs(dT)>=.05,abs(dV)>=.05;print('joint',(A&B).sum(),(A&~B).sum(),(~A&B).sum(),(~A&~B).sum(),'P(T farther|V farther)')
    for n,X,s in(('W',W,-1),('H',H,1),('D',D,-1)):
        a=s*(X['V5off']-X['T5off']);b=s*((X['V5off']-X['T5off'])-(X['V5on']-X['T5on']));print(n,'H1 dz(+ = V closer) %.2f [%.2f,%.2f]'%dzci(a),'H2 %.2f [%.2f,%.2f]'%dzci(b))
    u,v=dT+dV,dT-dV;print('MP r',S.pearsonr(u,v)[0])

# 이미지를 바꾼 폭으로 나눈 변동성 점검(페이지 결과 4절)
from page_stats import *

Q=[json.loads(l) for l in open(ROOT+'/results/analyze/colors.jsonl')]
def by(k,s,c):
    d=collections.defaultdict(list)
    for r in Q:d[r['id'].split('_')[1]].append(r[k][str(s)][c])
    return np.array([np.mean(d[x]) for x in sc])
def norm(a,b,m,n,ix=g):
    f=lambda k:(a[k].std(-1,ddof=1)/m[k].mean(-1))/(b[k].std(-1,ddof=1)/n[k].mean(-1));return f(np.arange(len(a))),*np.percentile(f(ix),[2.5,97.5])
mT,mV,nT,nV=by('vsN',25,'T5off'),by('vsN',25,'V5off'),by('vsN',25,'T5on'),by('vsN',25,'V5on')
if __name__=='__main__':
    for l,a,b,m,n in(('off',dT,dV,mT,mV),('on',eT,eV,nT,nV)):
        r=m[g].mean(1)/n[g].mean(1);print(l,'move',m.mean(),n.mean(),'ratio %.2f [%.2f,%.2f]'%(m.mean()/n.mean(),*np.percentile(r,[2.5,97.5])),'T>V scenes',(m>n).sum(),S.wilcoxon(m,n).pvalue,'normalized SD ratio %.2f [%.2f,%.2f]'%norm(a,b,m,n))
    k=np.argsort(-abs(dT))[3:];h=np.random.default_rng(20261226).integers(0,46,(10000,46));print('minus3 move ratio',mT[k].mean()/mV[k].mean(),'norm %.2f [%.2f,%.2f]'%norm(dT[k],dV[k],mT[k],mV[k],h))
    for s in(3,6,10,15):print(s,by('own',s,'T5off').mean(),by('own',s,'V5off').mean())

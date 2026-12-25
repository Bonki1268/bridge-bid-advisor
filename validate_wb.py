"""拿制度 CSV 和 WBridge5 的實際叫品比對（開叫，以及對手沒插叫時的第一應叫）。
用法：python validate_wb.py sayc.csv test.txt [--from 0] [--to 5000] [-v]
資料格式：每行一副；52 張牌（點數*4+花色，♣♦♥♠，第 i 張發給 i%4 = 北東南西），接著叫牌（52 Pass、53 X、54 XX、55 起 1♣…7NT），再接 52 張打牌。北家發牌，雙方無身價。"""
import argparse
from collections import Counter,defaultdict
import check_system as C
SUIT='shdc'
WEIGHTS={'開叫':(.30,.30,.20),'應叫':(.25,.45,.25)}   # 正確性、建設性、彈性
FORCE={'GF':1,'F1':.7,'INV':.4,'NF':.1,'SO':0,'PRE':0}
PREEMPT={'2D','2H','2S','3C','3D','3H','3S','4C','4D','4H','4S','5C','5D'}
def hand(cards):
    R=[[] for _ in SUIT]
    for c in cards: R[3-c%4].append(c//4)
    pts=[sum(max(0,r-8) for r in x) for x in R]
    good=[sum(r>=10 for r in x)>=2 or sum(r>=8 for r in x)>=3 for x in R]
    return sum(pts),[len(x) for x in R],{'good_suit':good,'fair_suit':[p>=3 for p in pts]}
def call(a): return {52:'P',53:'X',54:'XX'}.get(a) or f'{(a-55)//5+1}{"CDHSN"[(a-55)%5]}'
def boards(path):
    for line in open(path):
        v=list(map(int,line.split())); d=v[:52]; assert sorted(d)==list(range(52)); a=[]
        while len(a)<4 or a[-3:]!=[52]*3: a.append(v[52+len(a)])
        assert len(v)-52-len(a) in (0,52); yield [hand(d[k::4]) for k in range(4)],[call(x) for x in a]
def decisions(path,lo,hi,nodes):
    for n,(H,A) in enumerate(boards(path)):
        if not lo<=n<hi: continue
        i=next((i for i,c in enumerate(A) if c!='P'),None)
        for k in range(4 if i is None else i+1): yield '開叫','-',A[k],H[k],k+1
        if i is not None and A[i+1]=='P' and A[i]+' (P)' in nodes: yield '應叫',A[i]+' (P)',A[i+2],H[(i+2)%4],i+1
def usable(r,hd,seat):
    if r['when'] and str(seat) not in r['when']: return False
    return all(hd[2][q][SUIT.index(r['call'][1].lower())] for q in ('good_suit','fair_suit') if q in r['_f'])
def allowed(rows,hd,seat): return list(dict.fromkeys(r['call'] for r in rows if usable(r,hd,seat) and C.fits(r,*hd[:2])))
def fit(x,lo,hi,top):
    if hi>=top: return .8+.2*min(1,(x-lo)/2) if x>=lo else max(0,.8-.4*(lo-x))
    if lo<=x<=hi: return 1 if hi==lo else 1-.2*abs(x-(lo+hi)/2)/((hi-lo)/2)
    return max(0,.8-.4*(lo-x if x<lo else x-hi))
def narrow(lo,hi,top): return .7 if hi>=top else max(.7,1-.05*max(0,hi-lo-4))
def accuracy(r,hd):
    h,L,_=hd; f=r['_f']
    if ('balanced' in f and not C.balanced(L)) or ('unbalanced' in f and C.balanced(L)) or ('shortness' in f and min(L)>1) or not C.cond_ok(r['_c'],L): return 0
    v=[]
    if r['hcp_min'] or r['hcp_max']: v.append(fit(h,*r['_h'],37)*(1 if r['pt_type'] else narrow(*r['_h'],37)))
    if r['pt_type']:
        p=C.opening_pts(h,L) if r['pt_type']=='OP' else C.support_pts(h,L,r['_t']); v.append(fit(p,*r['_p'],99)*narrow(*r['_p'],99))
    miss=sum(max(0,a-n)+max(0,n-b) for n,(a,b) in zip(L,r['_l']))
    return (min(v) if v else .7)*max(0,1-.4*miss)
def constructive(r):
    lo,hi,top=(*r['_p'],99) if r['pt_type'] else (*r['_h'],37)
    return .6*(1 if hi>=top else min(1,(hi-lo)/12))+.4*FORCE[r['forcing']]
def flexibility(r):   # MVP：還沒有後續叫品的數量，只算離 3NT 還有幾階
    c=r['call']; step=-1 if c=='P' else (int(c[0])-1)*5+'CDHSN'.index(c[1])
    return min(1,.5*max(0,(14-step)/14))
def factors(rows,hd,seat):
    out=[]
    for r in rows:
        if usable(r,hd,seat) and (a:=accuracy(r,hd))>=.3: out.append((r['call'],a,constructive(r),flexibility(r)))
    return out
def best(fs,w):
    if not fs: return None
    return max(fs,key=lambda x:(round(min(1,x[1]/.6)*(w[0]*x[1]+w[1]*x[2]+w[2]*x[3])/sum(w),6),x[0]))[0]
def nodes_of(path):
    rows=C.load(path); err=C.prepare(rows); assert not err,err
    N=defaultdict(list)
    for r in rows:
        if r['node']!='ask': N[r['auction']].append(r)
    return N
def main():
    p=argparse.ArgumentParser(); p.add_argument('system'); p.add_argument('data'); p.add_argument('--from',dest='lo',type=int,default=0); p.add_argument('--to',dest='hi',type=int,default=10**9); p.add_argument('-v',action='store_true'); o=p.parse_args()
    N=nodes_of(o.system); c=Counter(); miss=Counter(); seen={}
    for ph,nd,act,hd,seat in decisions(o.data,o.lo,o.hi,N):
        ok=allowed(N[nd],hd,seat); fs=factors(N[nd],hd,seat); F=best(fs,WEIGHTS[ph]); G=best(fs,(1,0,0))
        c[ph,'n']+=1; c[ph,'ok']+=act in ok; c[ph,'F']+=F==act; c[ph,'G']+=G==act; c[ph,'k']+=len(ok)
        if act not in ok: miss[nd,act,'/'.join(ok)]+=1; seen.setdefault((nd,act,'/'.join(ok)),[]).append(f'{hd[0]}點{"-".join(map(str,hd[1]))}')
        if len(ok)>1:
            t=ph+('（含阻擊）' if ph=='開叫' and PREEMPT&set(ok) else '')
            c[t,'dn']+=1; c[t,'dok']+=act in ok; c[t,'dF']+=F==act; c[t,'dG']+=G==act; c[t,'dR']+=(act in ok)/len(ok); c[t,'only3']+=F==act!=G; c[t,'only1']+=G==act!=F
    for ph in WEIGHTS:
        n=c[ph,'n']; print(f'{ph} {n} 次：WBridge5 的叫品在定義內 {100*c[ph,"ok"]/n:.1f}%（平均 {c[ph,"k"]/n:.2f} 個合理叫品）；三因子命中 {100*c[ph,"F"]/n:.1f}%；只看正確性命中 {100*c[ph,"G"]/n:.1f}%')
    for t in ('開叫','應叫','開叫（含阻擊）'):
        n=c[t,'dn']
        if n: print(f'決策點 {t} {n} 次：三因子 {100*c[t,"dF"]/n:.1f}%；只看正確性 {100*c[t,"dG"]/n:.1f}%；亂猜 {100*c[t,"dR"]/n:.1f}%；WBridge5 在定義內 {100*c[t,"dok"]/n:.1f}%；只有三因子對 {c[t,"only3"]}、只有正確性對 {c[t,"only1"]}')
    if o.v:
        print('\n次數、節點、WBridge5 叫的、CSV 允許的、例子')
        for k,n in miss.most_common(40): print(n,*k,seen[k][:4])
if __name__=='__main__': main()

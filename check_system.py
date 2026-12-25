"""檢查制度 CSV：欄位合法、每手牌都有叫品可叫。用法：python check_system.py sayc.csv"""
import csv,re,sys,itertools
from collections import defaultdict
SUITS='shdc'
def load(path):
    with open(path,encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def span(v,top=13):
    v=v.strip()
    if not v: return 0,top
    if v.endswith('+'): return int(v[:-1]),top
    if '..' in v:
        a,b=v.split('..'); return int(a),int(b) if b else top
    return int(v),int(v)
OPS={'<=':lambda a,b:a<=b,'>=':lambda a,b:a>=b,'=':lambda a,b:a==b,'<':lambda a,b:a<b,'>':lambda a,b:a>b}
TERM=re.compile(r'^([shdc])(<=|>=|=|<|>)([shdc]|\d+)$')
def parse_cond(t):
    if not t.strip(): return []
    out=[]
    for part in t.split('|'):
        terms=[]
        for x in part.split(';'):
            m=TERM.match(x.strip())
            if not m: raise ValueError('cond 看不懂：'+x)
            terms.append(m.groups())
        out.append(terms)
    return out
def cond_ok(cond,L):
    val=lambda t:L[SUITS.index(t)] if t in SUITS else int(t)
    return not cond or any(all(OPS[o](val(a),val(b)) for a,o,b in g) for g in cond)
def balanced(L): return sorted(L,reverse=True) in ([4,3,3,3],[4,4,3,2],[5,3,3,2])
def opening_pts(h,L): return h+sum({0:3,1:2,2:1}.get(n,0) for n in L)
def support_pts(h,L,t):
    k=L[SUITS.index(t)]; tb={0:5,1:3,2:1} if k>=4 else {0:3,1:2,2:1}
    return h+sum(tb.get(n,0) for i,n in enumerate(L) if SUITS[i]!=t)
def fits(r,h,L):
    """回傳這手牌是否完全符合這一列；good_suit、fair_suit 要看牌張，這裡不檢查"""
    lo,hi=r['_h']
    if not lo<=h<=hi: return False
    if not all(a<=n<=b for n,(a,b) in zip(L,r['_l'])): return False
    fl=r['_f']
    if 'balanced' in fl and not balanced(L): return False
    if 'unbalanced' in fl and balanced(L): return False
    if 'shortness' in fl and min(L)>1: return False
    if not cond_ok(r['_c'],L): return False
    if r['pt_type']:
        p=opening_pts(h,L) if r['pt_type']=='OP' else support_pts(h,L,r['_t'])
        a,b=r['_p']
        if not a<=p<=b: return False
    return True
def prepare(rows):
    err=[]
    for i,r in enumerate(rows,2):
        try:
            r['_h']=(int(r['hcp_min'] or 0),int(r['hcp_max'] or 37)); r['_p']=(int(r['pt_min'] or 0),int(r['pt_max'] or 99))
            r['_l']=[span(r[s]) for s in SUITS]; r['_c']=parse_cond(r['cond']); r['_f']=set(filter(None,r['flags'].split(';')))
            assert r['_f']<={'balanced','unbalanced','shortness','good_suit','fair_suit'},'flags 不認得'
            assert r['forcing'] in {'GF','F1','INV','NF','SO','PRE'},'forcing 不認得'
            assert r['node'] in {'decide','describe','ask'},'node 不認得'
            assert r['pt_type'] in {'','OP','SP'},'pt_type 不認得'
            m=re.match(r'\d([CDHS]) ',r['auction']+' '); r['_t']=m.group(1).lower() if m else None
        except Exception as e: err.append(f'第 {i} 列 {r["auction"]} {r["call"]}：{e}')
    return err
MAXH={0:0,1:4,2:7,3:9}
def feasible():
    for s,h,d in itertools.product(range(14),repeat=3):
        c=13-s-h-d
        if c<0: continue
        L=[s,h,d,c]; low=sum(max(0,n-9) for n in L); top=min(37,sum(MAXH.get(n,10) for n in L))
        lo=sum({10:1,11:3,12:6,13:10}.get(n,0) for n in L)
        for p in range(lo,top+1): yield p,L
def main(path):
    rows=load(path); err=prepare(rows)
    print(f'{len(rows)} 列'); print('\n'.join(err) or '欄位檢查：通過')
    nodes=defaultdict(list)
    for r in rows:
        if r['node']!='ask': nodes[r['auction']].append(r)
    hands=list(feasible()); bad=0
    for a,rs in nodes.items():
        miss=[(p,L) for p,L in hands if not any(fits(r,p,L) for r in rs)]
        bad+=len(miss)
        print(f'{a:8} 叫品 {len({r["call"] for r in rs}):2}  沒有叫品可叫的組合 {len(miss)} / {len(hands)}', '' if not miss else '例：'+'；'.join(f'{p}點 {"-".join(map(str,L))}' for p,L in miss[:6]))
    return 1 if err or bad else 0
if __name__=='__main__': sys.exit(main(sys.argv[1]))

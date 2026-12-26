"""Exhaust first-contact computations with at most B completed excursions at
EACH left cut, over arbitrarily many cells and arbitrarily long running time.
The regular language at depth d describes all possible hidden histories after
exposing d unknown cells. Empty language proves the bound; epsilon gives an
actual finite witness. A repeated language gives an induction (no epsilon).
"""
from collections import defaultdict,deque
from functools import lru_cache
from spatial import minimize,build,initial,N
from crossing import CALL,ENTER,TOKEN,SIG,Avoid,local_rules
from contact import RULE


def truncate(K,B,cap):
    rows,fin=K; pred=[[] for _ in rows]
    for i,row in enumerate(rows):
        for j in set(row):
            if j>=0: pred[j].append(i)
    dist={i:0 for i in fin}; queue=list(fin)
    for i in queue:
        for j in pred[i]:
            if j not in dist: dist[j]=dist[i]+1; queue.append(j)
    def moves(s):
        i,left=s
        return i in fin,[(t,(j,left-1)) for t,j in enumerate(rows[i]) if dist.get(j,B+1)<left]
    return build((0,B),moves,cap)


def lift(K,H,B,cap,bits=(0,1)):
    rows,fin=K; active=[sorted({SIG[t][0] for t,j in enumerate(row) if j>=0}) for row in rows]
    # Epsilon-NFA. Assign shortest hidden distances before determinizing; omit
    # paths that cannot possibly reach acceptance within the remaining budget.
    start=[(0,b,'','') for b in bits]; ids={s:i for i,s in enumerate(start)}; order=list(start)
    eps=[]; edges=[]; rev=[]; goals=set()
    for idx,(i,b,q0,q) in enumerate(order):
        zero=[]; one=[]
        if not q:
            if i in fin:goals.add(idx)
            zero=[(i,b,c,c) for c in active[i]]
        else:
            op=RULE[q,b]
            if op:
                w,d,r=op
                if d=='R':
                    j=rows[i][TOKEN[q0,r]]
                    if j>=0: zero=[(j,w,'','')]
                else: one=[(TOKEN[r,p],(i,w,q0,p)) for p in ENTER]
        def idxof(s):
            if s not in ids:ids[s]=len(ids);order.append(s)
            return ids[s]
        eps.append(tuple(idxof(s) for s in zero));edges.append(tuple((t,idxof(s)) for t,s in one))
    rev=[[] for _ in order]
    for i in range(len(order)):
        for j in eps[i]:rev[j].append((i,0))
        for _,j in edges[i]:rev[j].append((i,1))
    dist=[B+1]*len(order);todo=deque(goals)
    for i in goals:dist[i]=0
    while todo:
        i=todo.popleft()
        for j,w in rev[i]:
            n=w+dist[i]
            if dist[j]>n:
                dist[j]=n;(todo.append if w else todo.appendleft)(j)
    @lru_cache(maxsize=None)
    def silent(i):
        seen={i};todo=[i];out=set();goal=False
        for j in todo:
            goal|=j in goals
            if edges[j]:out.add(j)
            for n in eps[j]:
                if dist[n]<=B and n not in seen:seen.add(n);todo.append(n)
        return goal,frozenset(out)
    def merge(states,left):
        goal=False;out=set()
        for i in states:
            if dist[i]>left:continue
            g,o=silent(i);goal|=g;out.update(j for j in o if dist[j]<=left)
        return goal,frozenset(out)
    def moves(state):
        g,pend,h,left=state; by=defaultdict(set);out=[]
        for i in pend:
            for t,j in edges[i]:
                if dist[j]<left:by[t].add(j)
        for t,states in by.items():
            hh=H.trans.get((h,t))
            if hh is None:continue
            a,s=merge(states,left-1)
            if a or s:out.append((t,(a,s,hh,left-1)))
        return g,out
    try:return build((*merge(range(len(start)),B),(),B),moves,cap)
    finally:silent.cache_clear()


def run(a,pref,B,k,depth,cap):
    H=Avoid(local_rules(k) if k else set());K=truncate(initial(a,pref,H,cap),B,cap); seen=set()
    for d in range(depth+1):
        print('B',B,'unknown cells',d,'states',len(K[0]),'finals',len(K[1]),flush=True)
        if 0 in K[1]: return 'witness-exists',d
        if not K[1]:return 'empty',d
        if K in seen:return 'repeat',d
        if d==depth:break
        seen.add(K);K=lift(K,H,B,cap)
    return 'depth-cap',d

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('a',type=int);ap.add_argument('prefix');ap.add_argument('B',type=int)
    ap.add_argument('--k',type=int,default=3);ap.add_argument('--depth',type=int,default=80);ap.add_argument('--cap',type=int,default=50000)
    a=ap.parse_args();print('verdict',run(a.a,a.prefix,a.B,a.k,a.depth,a.cap))

"""Regular first-contact languages viewed from consecutive left tape cuts.

At each cut input tokens (q,p) are completed excursions into its unexplored
left half. A word is accepted if the represented right region can hit the
marker in the bad state. Moving the cut left by one unknown cell is a regular
transduction. No time bound, but automaton size can grow very quickly.
"""
from collections import defaultdict,deque
from functools import lru_cache
from contact import RULE, ENTER
from crossing import SIG, TOKEN, CALL, Avoid, local_rules

# DFA: (transition rows, final set), state 0 initial, -1 means dead.
N=len(SIG)

def minimize(rows,final):
    pred=[[] for _ in rows]
    for i,row in enumerate(rows):
        for j in set(row):
            if j>=0: pred[j].append(i)
    hot=set(final); todo=list(final)
    for i in todo:
        for j in pred[i]:
            if j not in hot:hot.add(j);todo.append(j)
    if 0 not in hot: return ((-1,)*N,),frozenset()
    hot=sorted(hot); cls={i:int(i in final) for i in hot}
    while True:
        uniq={}; nxt={i:uniq.setdefault((i in final,tuple(cls.get(j,-1) for j in rows[i])),len(uniq)) for i in hot}
        if nxt==cls:break
        cls=nxt
    rep={c:i for i,c in cls.items()}; ids={cls[0]:0}; todo=[cls[0]]; ans=[]; acc=set()
    for c in todo:
        i=rep[c]; row=[]
        if i in final:acc.add(ids[c])
        for j in rows[i]:
            if j not in cls: row.append(-1);continue
            d=cls[j]
            if d not in ids: ids[d]=len(ids);todo.append(d)
            row.append(ids[d])
        ans.append(tuple(row))
    return tuple(ans),frozenset(acc)


def build(start,moves,cap):
    ids={start:0}; todo=[start]; rows=[]; final=set()
    for i,s in enumerate(todo):
        acc,edges=moves(s); row=[-1]*N
        if acc:final.add(i)
        for t,v in edges:
            if v not in ids:
                if len(ids)>=cap:raise OverflowError('DFA state budget')
                ids[v]=len(ids);todo.append(v)
            row[t]=ids[v]
        rows.append(row)
    return minimize(rows,final)


def initial(a,prefix,H,cap):
    guard=prefix[::-1]+'101'+'10'*a+'1'; n=len(guard)
    @lru_cache(maxsize=None)
    def step(q,u,i):
        seen=set()
        while 0<=i<n:
            s=q,u,i
            if s in seen:return '-',0
            seen.add(s); op=RULE[q,(u>>i)&1]
            if op is None:return '-',0
            b,d,q=op; u=u&~(1<<i)|b<<i; i+=1 if d=='R' else -1
        if i==n: return ('!' if q=='E' and not (u>>(n-2))&1 else '-'),0
        return q,u
    def moves(s):
        q,u,h=s
        return (q=='!',[]) if q in '-!' else (False,[(TOKEN[q,p],(*step(p,u,0),hh)) for p,hh in H.replies(h,q)])
    return build((*step('E',int(guard[::-1],2),len(prefix)-1),()),moves,cap)


def project(K,H,cap,initial_bits=(0,1)):
    rows,final=K
    active=[{q for t,(q,p) in enumerate(SIG) if row[t]>=0} for row in rows]
    @lru_cache(maxsize=None)
    def epsilon(start):
        seen=set();todo=[start];acc=False; emitted=set()
        for s in todo:
            if s in seen:continue
            seen.add(s); i,b,q0,q=s
            if q is None:
                acc|=i in final
                for c in active[i]:todo.append((i,b,c,c))
            else:
                op=RULE[q,b]
                if op is None:continue
                w,d,r=op
                if d=='R':
                    j=rows[i][TOKEN[q0,r]]
                    if j>=0:todo.append((j,w,None,None))
                else:emitted.add((r,i,w,q0))
        return acc,frozenset(emitted)
    def merge(starts):
        acc=False;out=set()
        for v in starts:
            a,s=epsilon(v);acc|=a;out.update(s)
        return acc,frozenset(out)
    def moves(state):
        acc,pend,h=state; by=defaultdict(list); out=[]
        for q,i,w,q0 in pend: by[q].append((i,w,q0))
        for q,poss in by.items():
            for p,hh in H.replies(h,q):
                a,s=merge((i,w,q0,p) for i,w,q0 in poss)
                if a or s:out.append((TOKEN[q,p],(a,s,hh)))
        return acc,out
    try:return build((*merge((0,b,None,None) for b in initial_bits),()),moves,cap)
    finally: epsilon.cache_clear()

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('a',type=int);ap.add_argument('prefix');ap.add_argument('k',type=int);ap.add_argument('depth',type=int)
    ap.add_argument('--cap',type=int,default=20000)
    args=ap.parse_args();H=Avoid(local_rules(args.k) if args.k else set()); K=initial(args.a,args.prefix,H,args.cap)
    for n in range(args.depth+1):
        print('unknown cells',n,'min states',len(K[0]),'epsilon',0 in K[1],flush=True)
        if not K[1] or 0 in K[1] or n==args.depth:break
        K=project(K,H,args.cap)

"""Build a regular-language certificate for the 180739 marked first-contact test.
See CUTS.md. No dependencies beyond Python. The checker does not import this file.
"""
from collections import defaultdict,deque
from functools import lru_cache
import argparse, gzip, json, os
from return_map import MACHINE

ENTER = 'ABDE'  # only states reached by moving right
RIGHT = {q: i for i, q in enumerate(ENTER)}
RULE = { (chr(65+i),b): (int(s[0]),s[1],s[2]) if s!='---' else None
         for i,row in enumerate(MACHINE.split('_'))
         for b,s in enumerate((row[:3],row[3:])) }
CALL='BCDEF'
SIG=[(q,p) for q in CALL for p in ENTER]
TOKEN={qp:i for i,qp in enumerate(SIG)}

class Interface:
    def __init__(self,k,words):
        self.k=k; self.words=words

    @lru_cache(maxsize=None)
    def replies(self,h,q):
        out=[]
        for p in ENTER:
            seq=h+(TOKEN[q,p],)
            if seq in self.words:
                out.append((p,seq[1:] if len(seq)==self.k else seq))
        return tuple(out)


def compose(H):
    # A single new rightmost cell with any initial bit. Histories in H are
    # shared across its internal calls, including across separate queries.
    @lru_cache(maxsize=None)
    def respond(q,b,h):
        todo=[(q,b,h)]; seen=set(); out=set()
        for q,b,h in todo:
            if (q,b,h) in seen: continue
            seen.add((q,b,h)); op=RULE[q,b]
            if op is None: continue
            w,d,r=op
            if d=='R': out.add((r,w,h))
            else: todo.extend((p,w,hh) for p,hh in H.replies(h,r))
        return tuple(out)
    words={()}
    def visit(s,states):
        if len(s)==H.k: return
        nxt={}
        for b,h in states:
            for q in CALL:
                for p,bb,hh in respond(q,b,h):
                    nxt.setdefault(TOKEN[q,p],set()).add((bb,hh))
        for token,st in nxt.items():
            ns=s+(token,); words.add(ns); visit(ns,st)
    visit((),[(0,()),(1,())]); respond.cache_clear(); H.replies.cache_clear()
    return words


def closure(k,verbose=False):
    if k<1: raise ValueError('k must be positive')
    words={()}; rounds=0
    while True:
        new=compose(Interface(k,words)); rounds+=1
        if verbose: print('closure',k,rounds,len(new),flush=True)
        if new==words: return Interface(k,new)
        if not words<=new: raise AssertionError('nonmonotone iteration')
        words=new


class Avoid:
    def __init__(self,ban):
        self.ban=frozenset(ban); pref={()}
        for w in ban: pref.update(w[:i] for i in range(1,len(w)))
        self.trans={}
        for h in pref:
            for t in range(len(SIG)):
                s=h+(t,)
                while s not in pref and s not in self.ban: s=s[1:]
                # If a forbidden proper suffix is also a prefix of a different
                # rule, do not miss it. local_rules() contains only minimal forbidden factors.
                if s not in self.ban: self.trans[h,t]=s
        self.pref=pref

    def replies(self,h,q):
        return [(p,self.trans[h,t]) for p in ENTER if (h,t:=TOKEN[q,p]) in self.trans]


def local_rules(k):
    words=closure(k).words
    return {h+(t,) for h in words if len(h)<k for t in range(len(SIG))
            if h+(t,) not in words and (h+(t,))[1:] in words}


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


def dump(path,doc):
    with open(path+'.new','wb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as f:
            f.write(json.dumps(doc,separators=(',',':')).encode())
    os.replace(path+'.new',path)


def run(a,prefix,B,k,depth,cap,path):
    if a<1 or min(B,k,depth)<0 or cap<1 or any(c not in '01' for c in prefix):
        raise ValueError('invalid target/budget')
    target=[MACHINE,a,prefix,B,k]; chain=[]
    if path and os.path.exists(path):
        with gzip.open(path,'rt') as f:doc=json.load(f)
        if doc['target']!=target:raise ValueError('checkpoint target mismatch')
        ban={tuple(w) for w in doc['ban']}; chain=doc['chain']; rows,fin=chain[-1]
        K=tuple(map(tuple,rows)),frozenset(fin); d=len(chain)-1
    else:
        ban=local_rules(k) if k else set(); H=Avoid(ban)
        K=truncate(initial(a,prefix,H,cap),B,cap);d=0
        chain.append([K[0],sorted(K[1])]);
    H=Avoid(ban)
    while True:
        print('B',B,'extra cells',d,'states',len(K[0]),'finals',len(K[1]),flush=True)
        if path:dump(path,dict(target=target,ban=sorted(ban),chain=chain))
        if 0 in K[1]:return 'finite witness exists',d
        if not K[1]:return 'excluded within the crossing budget',d
        if d>=depth:return 'inconclusive: depth cap',d
        K=lift(K,H,B,cap);d+=1;chain.append([K[0],sorted(K[1])])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('a',type=int);ap.add_argument('prefix');ap.add_argument('B',type=int)
    ap.add_argument('--k',type=int,default=3);ap.add_argument('--depth',type=int,default=80)
    ap.add_argument('--cap',type=int,default=55000);ap.add_argument('--save')
    args=ap.parse_args();print(run(args.a,args.prefix,args.B,args.k,args.depth,args.cap,args.save))

"""Standalone inclusion checker for the 180739 crossing lower bound. No imports
from the search/turn code. Run: python3 check_cuts.py cut25.json.gz
"""
import gzip,json,sys
from collections import deque
from functools import lru_cache

M='1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD'
T={(q,b):row[3*b:3*b+3] for q,row in zip('ABCDEF',M.split('_')) for b in (0,1)}
letters=[q+r for q in 'BCDEF' for r in 'ABDE']; token={w:i for i,w in enumerate(letters)}


def need(test,message):
    if not test: raise ValueError(message)


class History:
    def __init__(self,ban):
        self.ban=set(map(tuple,ban)); self.width=max(map(len,self.ban),default=1)
        need(all(w and all(t in range(20) for t in w) for w in self.ban),'bad forbidden word')
    @lru_cache(maxsize=None)
    def ret(self,h,q):
        pairs=[]
        for r in 'ABDE':
            hh=h+(token[q+r],)
            if not any(hh[i:] in self.ban for i in range(len(hh))):
                pairs.append((r,() if self.width==1 else hh[-(self.width-1):]))
        return tuple(pairs)
    def check(self):
        # Can one arbitrary cell produce any forbidden outer word given that
        # its own subcalls avoid ALL forbidden factors? Check with raw ops.
        for word in self.ban:
            todo=[(0,letters[word[0]][0],b,()) for b in (0,1)]; seen=set()
            while todo:
                state=todo.pop()
                if state in seen: continue
                seen.add(state); i,q,b,h=state; w,d,r=T[q,b]
                if d=='-':continue
                bit=int(w)
                if d=='L':todo.extend((i,p,bit,hh) for p,hh in self.ret(h,r))
                elif r==letters[word[i]][1]:
                    need(i+1<len(word),'noninductive forbidden word: '+str(word))
                    todo.append((i+1,letters[word[i+1]][0],bit,h))


class DFA:
    def __init__(self,data):
        self.rows,self.fin=data[0],set(data[1]);n=len(self.rows)
        need(n>0 and all(len(row)==20 and all(-1<=j<n for j in row) for row in self.rows),'bad DFA')
        need(all(0<=j<n for j in self.fin),'bad accepting state')
    def step(self,i,q,r):return self.rows[i][token[q+r]] if i>=0 else -1


def outer(H,D,B,a,pref):
    bits=pref[::-1]+'101'+'10'*a+'1'; limit=len(bits)
    @lru_cache(maxsize=None)
    def run(q,tape,head):
        seen=set()
        while 0<=head<limit:
            cur=q,tape,head
            if cur in seen:return '-',0
            seen.add(cur); b=(tape>>head)&1; w,d,r=T[q,b]
            if w=='-':return '-',0
            if str(b)!=w:tape^=1<<head
            q=r;head+=1 if d=='R' else -1
        if head<0:return q,tape
        return ('!' if q=='E' and tape & (1<<(limit-2))==0 else '-'),0
    start=(*run('E',int(bits[::-1],2),len(pref)-1),(),0); todo=deque([(start,0)]);seen={start}
    while todo:
        (q,u,h,i),n=todo.popleft()
        if q=='!':need(i in D.fin,'missing initial bad-contact trace')
        if n==B or q in '!-':continue
        for r,hh in H.ret(h,q):
            state=(*run(r,u,0),hh,D.step(i,q,r))
            if state not in seen:seen.add(state);todo.append((state,n+1))
    return len(seen)


def transfer(H,A,D,B):
    # Product of ONE physical cell, the outer obligation A, and the complement
    # of the proposed inner obligation D. Layer by completed inner calls.
    opts=[tuple(q for q in 'BCDEF' if any(row[token[q+r]]>=0 for r in 'ABDE')) for row in A.rows]
    # Compute zero-inner-call closure independently by running the single cell
    # until it requests the next left return. Start with q=the physical state,
    # c=the outstanding outer call; '' means no outstanding call.
    @lru_cache(maxsize=None)
    def advance(i,b,c,q):
        todo=[(i,b,c,q)];seen=set();emitted=set();ok=False
        while todo:
            v=todo.pop()
            if v in seen:continue
            seen.add(v);i,b,c,q=v
            if not q:
                ok |= i in A.fin
                todo.extend((i,b,p,p) for p in opts[i]);continue
            w,d,p=T[q,b]
            if d=='-':continue
            if d=='L':emitted.add((p,i,int(w),c))
            else:
                j=A.step(i,c,p)
                if j>=0:todo.append((j,int(w),'',''))
        return ok,tuple(emitted)
    # Identical concrete product states found at a smaller distance dominate.
    todo=deque(); seen=set()
    def add(i,b,c,q,h,di,n):
        acc,ends=advance(i,b,c,q)
        need(not acc or di in D.fin,'one-cell inclusion failed')
        if n<B:
            for p,ai,w,orig in ends:
                v=p,ai,w,orig,h,di
                if v not in seen:seen.add(v);todo.append((v,n))
    for b in (0,1):add(0,b,'','',(),0,0)
    while todo:
        (p,i,b,c,h,j),n=todo.popleft()
        for r,hh in H.ret(h,p):add(i,b,c,r,hh,D.step(j,p,r),n+1)
    advance.cache_clear();return len(seen)


def main(path):
    with gzip.open(path,'rt') as f:doc=json.load(f)
    m,a,pref,B,_=doc['target'];need(m==M and a>=1 and B>=0 and all(c in '01' for c in pref),'bad target')
    H=History(doc['ban']);H.check();print('inductive forbidden words',len(H.ban),flush=True)
    chain=[DFA(d) for d in doc['chain']];need(chain and not chain[-1].fin,'last language not empty')
    need(all(0 not in D.fin for D in chain),'empty trace admitted at a cut')
    print('initial product',outer(H,chain[0],B,a,pref),flush=True)
    for j,(A,D) in enumerate(zip(chain,chain[1:])):
        print('cut',j+1,'product',transfer(H,A,D,B),flush=True)
    print(f'PASS: a={a} prefix={pref}; dangerous contact requires >{B} completed excursions on at least one of {len(chain)} cuts')

if __name__=='__main__':main(sys.argv[1])

"""Finite-window crossing histories as an invariant for first-contact queries.

A symbol (call,return) records a completed excursion into an arbitrary left
half-tape, starting at its rightmost cell and exiting one cell to its right.
Build a k-local superset by single-cell composition from below. A window not
in the fixed point is impossible even for arbitrary left contents.
"""
from collections import Counter, deque
from functools import lru_cache
import argparse
from contact import RULE, ENTER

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


def can_hit(H,a,prefix,cap=500000):
    # Terminal marker p begins with 0001. Explore only cells strictly left of
    # it and strictly right of the interface cut. Initial E sees prefix[0].
    bits=prefix[::-1]+'101'+'10'*a+'1'; p=len(bits)
    @lru_cache(maxsize=None)
    def traverse(q,word,h):
        seen=set()
        while 0<=h<p:
            key=q,word,h
            if key in seen: return '-',0
            seen.add(key); op=RULE[q,(word>>h)&1]
            if op is None: return '-',0
            w,d,q=op; word=(word&~(1<<h))|(w<<h); h+=1 if d=='R' else -1
        if h==p: return ('!' if q=='E' and not (word>>(p-2))&1 else '-'),0
        return q,word
    q,u=traverse('E',int(bits[::-1],2),len(prefix)-1)
    start=(q,u,()); back={start:None}; queue=deque([start])
    while queue:
        cur=queue.popleft(); q,u,h=cur
        if q=='!':
            path=[]
            while back[cur]: cur,qp=back[cur]; path.append(qp)
            return 'may-hit',len(back),path[::-1]
        if q=='-': continue
        for r,hh in H.replies(h,q):
            nxt=(*traverse(r,u,0),hh)
            if nxt not in back:
                back[nxt]=(cur,q+r); queue.append(nxt)
                if len(back)>cap: return 'unknown',len(back),None
    return 'excluded',len(back),None

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('k',type=int); ap.add_argument('a',type=int); ap.add_argument('prefix')
    args=ap.parse_args(); H=closure(args.k,True)
    print('by length',sorted(Counter(map(len,H.words)).items()))
    print(can_hit(H,args.a,args.prefix))

"""Independently check the semi-infinite initial product, then reuse the verified
finite-cell inclusion checker. No generator, cost table or macro-map imports.
"""
from collections import deque
from functools import lru_cache
import gzip
import json
import sys
from check_cuts import M, T, History, DFA, transfer, need


@lru_cache(maxsize=None)
def right(q, ones, record):
    """A response from the actual right environment. No hardcoded glide cases.
    Recognize a translated cycle only with a checked footprint on the entire
    intervening run, same parity, and identical unread right tail.
    """
    head=0; seen=set(); marks=[]; tape=set(ones)
    while head>=0:
        if head>record:
            record=head
            if (head in (1,3)) or (head>=4 and head%2==0):tape.add(head)
            if head>=5 and head%2:
                near=tuple(head-i in tape for i in range(1,6))
                if q=='A' and near[:4]==(True,True,False,False):return '!',(),0
                if any(q==r and near==w and low>=site-5 for r,w,site,low in marks):
                    return '-',(),0
                marks.append([q,near,head,head])
        for mark in marks:mark[3]=min(mark[3],head)
        conf=(q,head,frozenset(tape),record)
        if conf in seen:return '-',(),0
        need(len(seen)<100000 and record<512,'unfinished symbolic ray query')
        seen.add(conf)
        w,d,r=T[q,int(head in tape)]
        if w=='-':return '-',(),0
        (tape.add if w=='1' else tape.discard)(head)
        head+=1 if d=='R' else -1;q=r
    return q,tuple(sorted(tape)),record


def initial_product(H,D,B):
    todo=deque();seen=set();danger=0
    def add(query,h,i,n):
        nonlocal danger
        q,ones,rec=query
        if q=='!':
            need(i in D.fin,'missing initial bad record trace');danger+=1
        elif q!='-' and n<B:
            state=(q,ones,rec,h,i)
            if state not in seen:seen.add(state);todo.append((state,n))
    for bits in ((),(0,)):add(right('E',bits,0),(),0,0)
    while todo:
        (q,ones,rec,h,i),n=todo.popleft()
        for r,hh in H.ret(h,q):add(right(r,ones,rec),hh,D.step(i,q,r),n+1)
    return len(seen),danger


def check(path):
    with gzip.open(path,'rt') as f:doc=json.load(f)
    machine,tag,B=doc['target']
    need(machine==M and tag=='original-01-first-visit-v1' and type(B)==int and B>=0,'bad target')
    H=History(doc['ban']);H.check();chain=[DFA(d) for d in doc['chain']]
    need(chain and not chain[-1].fin and all(0 not in d.fin for d in chain),'invalid final or epsilon')
    print('forbidden factors',len(H.ban),'initial (states, caught dangerous edges)',
          initial_product(H,chain[0],B),flush=True)
    for j,(outer,inner) in enumerate(zip(chain,chain[1:]),1):
        print('cut',j,'product',transfer(H,outer,inner,B),flush=True)
    print('PASS: any lethal original 01 needs at least',B+1,'completed excursions at one of',len(chain),'birth-relative cuts')

if __name__=='__main__':check(sys.argv[1])

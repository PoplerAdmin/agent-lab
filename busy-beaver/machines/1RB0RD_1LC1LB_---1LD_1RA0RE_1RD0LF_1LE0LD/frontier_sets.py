"""Exact first-contact search on regular finite sets of right environments.
The head reveals one fresh, unconstrained cell on each first exit to the
left. A shared binary trie represents the set of possible written tapes.
See FRONTIER.md. No step cutoff, no approximation or randomized choice.
"""
import argparse, gzip, json, os
from collections import deque
from functools import lru_cache
from return_map import MACHINE

OPS=[(int(t[0]),t[1],ord(t[2])-65) if t!='---' else None
     for row in MACHINE.split('_') for t in (row[:3],row[3:])]
# Output tuple indices: exits in A..F (A cannot occur), then a bit set
# at index 2*q+b for each first entry state q and observed p-2 bit b.
DANGER=1<<(2*4)
OPEN=1<<12  # first entry to the odd virgin zero is not D, E or certified A glide
EMPTY=(0,)*7

def entry(q,bits):
    return (1<<(2*q+bits[-2])) | (OPEN if q not in (3,4) and not (q==0 and bits[-5:]==[1,0,1,0,1]) else 0)


class Trie:
    def __init__(self,cap):
        self.kids=[(-1,-1),(-1,-1)];self.tab={};self.cap=cap
        self.join=lru_cache(maxsize=100000)(self._join)
        self.minus=lru_cache(maxsize=100000)(self._minus)
        self.visit=lru_cache(maxsize=100000)(self._visit)
    def node(self,l,r):
        if not(l or r):return 0
        k=l,r;i=self.tab.get(k)
        if i is None:
            if len(self.kids)>=self.cap:raise OverflowError('trie cap')
            self.tab[k]=i=len(self.kids);self.kids.append(k)
        return i
    def put(self,b,s):return self.node(0,s) if b else self.node(s,0)
    def word(self,w):
        j=1
        for c in reversed(w):j=self.put(int(c),j)
        return j
    def _join(self,l,r):
        if l==r or not r:return l
        if not l:return r
        a,b=self.kids[l];u,v=self.kids[r]
        return self.node(self.join(a,u),self.join(b,v))
    def _minus(self,l,r):
        if l==r or not l:return 0
        if not r:return l
        a,b=self.kids[l];u,v=self.kids[r]
        return self.node(self.minus(a,u),self.minus(b,v))
    def _visit(self,n,q,lang):
        if not lang:return EMPTY
        out=[0]*7
        if n==5:
            for code in range(32):
                j=lang;bits=[code>>i&1 for i in range(5)]
                for b in bits:
                    j=self.kids[j][b]
                    if not j:break
                if not j:continue
                p=q;h=0;seen=set()
                while 0<=h<5:
                    key=p,h,*bits
                    if key in seen:break
                    seen.add(key);op=OPS[2*p+bits[h]]
                    if op is None:break
                    bits[h],d,p=op;h+=1 if d=='R' else -1
                else:
                    if h==5:out[6]|=entry(p,bits)
                    else:out[p]=self.join(out[p],self.word(''.join(map(str,bits))))
            return tuple(out)
        # Input states at the first cell, with the remaining n-1 cells as a set.
        # A repeated configuration has no new outputs; difference is exact.
        todo=deque((q,b,l) for b,l in enumerate(self.kids[lang]) if l);seen={}
        while todo:
            p,b,l=todo.popleft();old=seen.get((p,b),0);l=self.minus(l,old)
            if not l:continue
            seen[p,b]=self.join(l,old);op=OPS[2*p+b]
            if op is None:continue
            w,d,r=op
            if d=='L':out[r]=self.join(out[r],self.put(w,l));continue
            ans=self.visit(n-1,r,l);out[6]|=ans[6]
            for s,t in enumerate(ans[:6]):
                if t:todo.append((s,w,t))
        return tuple(out)
    def packed(self,roots):
        ids={0:0,1:1};ok=[(-1,-1),(-1,-1)]
        def f(i):
            if i not in ids:
                a,b=map(f,self.kids[i]);ids[i]=len(ok);ok.append((a,b))
            return ids[i]
        rr=list(map(f,roots));return ok,rr
    def counts(self,roots):
        kids,rr=self.packed(roots);ct=[0,1]
        for l,r in kids[2:]:ct.append(ct[l]+ct[r])
        return sum(ct[i] for i in rr),len(kids)
    def clear(self):
        self.join.cache_clear();self.minus.cache_clear();self.visit.cache_clear()


def initial(tr,a,pref):
    if a<1 or not pref or any(c not in '01' for c in pref):raise ValueError('bad target')
    guard='101'+'10'*a+'1';w=pref[::-1]+guard;n=len(w);q=4;h=len(pref)-1;bits=list(map(int,w));seen=set()
    while 0<=h<n:
        cur=q,h,tuple(bits)
        if cur in seen:return n,EMPTY
        seen.add(cur);op=OPS[2*q+bits[h]]
        if op is None:return n,EMPTY
        bits[h],d,q=op;h+=1 if d=='R' else -1
    out=[0]*7
    if h<0:out[q]=tr.word(''.join(map(str,bits)))
    else:out[6]=entry(q,bits)
    return n,tuple(out)


def step(tr,n,roots,bit=None):
    ans=[0]*7
    for q,l in enumerate(roots):
        if not l:continue
        v=tr.visit(n+1,q,tr.node(l,l) if bit is None else tr.put(bit,l))
        for j in range(6):ans[j]=tr.join(ans[j],v[j])
        ans[6]|=v[6]
    return tuple(ans)


def save(path,obj):
    if not path:return
    with gzip.open(path+'.new','wt',compresslevel=1) as f:json.dump(obj,f,separators=(',',':'))
    os.replace(path+'.new',path)


def run(a,pref,maxd,cap,path):
    tr=Trie(cap)
    if path and os.path.exists(path):
        with gzip.open(path,'rt') as f:doc=json.load(f)
        if doc['target']!=[MACHINE,'entry5',a,pref]:raise ValueError('checkpoint target mismatch')
        n=doc['n'];d=doc['depth'];v=doc['roots'];nodes=doc['nodes']
        for i,(l,r) in enumerate(nodes[2:],2):
            if max(l,r)>=i or min(l,r)<0 or tr.node(l,r)!=i:raise ValueError('invalid DAG')
    else:n,v=initial(tr,a,pref);d=len(pref)-1
    while True:
        count,size=tr.counts(v[:6]);print(d,'frontier',count,'live DAG',size,'allocated',len(tr.kids),'contact mask',v[6],flush=True)
        if path:
            kids,rr=tr.packed(v[:6]);save(path,dict(target=[MACHINE,'entry5',a,pref],n=n,depth=d,roots=rr+[v[6]],nodes=kids))
        if v[6]&DANGER or not count or d>=maxd:return d,bool(v[6]&DANGER)
        v=step(tr,n,v[:6]);n+=1;d+=1

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('a',type=int);p.add_argument('prefix');p.add_argument('maxdepth',type=int)
    p.add_argument('--cap',type=int,default=500000);p.add_argument('--save');a=p.parse_args();run(a.a,a.prefix,a.maxdepth,a.cap,a.save)

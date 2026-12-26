"""Refine a finite left-tape memory against the shortest putative ancestral hit.
For fixed kind and j0, minimize over ALL odd record offsets p=5+2*j, j>=j0.
A reported witness must replay on a physical tape. Every completed round is
an atomic checkpoint; --check verifies its abstract cost from its predicates.
"""
import argparse
from functools import lru_cache
from heapq import heappop, heappush
import itertools
import json
import os
from pathlib import Path
from ray_weights import MACHINE, OPS, solve_graph


class Model:
    def __init__(self, patterns):
        # Memory = longest suffix in this finite set. Prefix closure above
        # length 4 guarantees that appending a bit depends only on memory.
        words={''.join(w) for w in itertools.product('01',repeat=4)}
        for w in patterns:
            if not w or any(c not in '01' for c in w):raise ValueError('bad pattern')
            words.update(w[:i] for i in range(5,len(w)+1))
        self.words=sorted(words,key=lambda w:(len(w),w)); self.n=len(words)
        ids={w:i for i,w in enumerate(self.words)}
        self.add=[];self.left=[[] for _ in self.words]
        for i,w in enumerate(self.words):
            row=[]
            for b in range(2):
                s=w+str(b)
                while s not in ids:s=s[1:]
                j=ids[s];row.append(j);self.left[j].append((i,b))
            self.add.append(row)

    def goal(self, kind):
        q,pat={'01':(0,'0011'),'001':(3,'001'),'0001':(4,'0?')}[kind]
        return {q*self.n+i for i,w in enumerate(self.words) if
                (w[-2]=='0' if pat=='0?' else w.endswith(pat))}


def first_goal(model, table, kind, j0):
    """Fixed prefix then an exact shortest path on the two parity layers."""
    n=model.n; goal=model.goal(kind); p=5+2*j0
    v={4*n+i:0 for i in range(n)};layers=[]
    for h in range(p):
        nex={};parent={}
        for s,c in v.items():
            for b in ((0,1) if h==0 else ((h%2 if h<=3 else 1-h%2),)):
                src=2*s+b
                for e,a in table[src].items():
                    w=c+a
                    if w<nex.get(e,w+1):nex[e]=w;parent[e]=(src,e)
        v=nex;layers.append(parent)
    stride=6*n
    # IDs below stride are odd-first entries, above are even-first entries.
    dist=v.copy();prev={};heap=[(w,s) for s,w in v.items()]
    from heapq import heapify
    heapify(heap)
    while heap:
        w,s=heappop(heap)
        if w!=dist.get(s):continue
        if s in goal:break
        parity,ctrl=divmod(s,stride);src=2*ctrl+parity
        for e,a in table[src].items():
            nxt=(1-parity)*stride+e;v2=w+a
            if v2<dist.get(nxt,v2+1):
                dist[nxt]=v2;prev[nxt]=(s,src,e);heappush(heap,(v2,nxt))
    else:return None,None
    cost=w;path=[]
    while s in prev:
        s,src,e=prev[s];path.append((src,e))
    for layer in reversed(layers):
        src,e=layer[s];path.append((src,e));s=src//2
    return cost,list(reversed(path))


def instructions(model, table, path):
    """Extract, do not store provenance for unused first-passage facts."""
    n=model.n
    @lru_cache(None)
    def children(s,e):
        qb,b=divmod(s,2);q,m=divmod(qb,n);w,d,r=OPS[2*q+b]
        full=table[s][e]
        if d=='R':
            assert full==1 and r*n+model.add[m][w]==e
            return ()
        for v,a in model.left[m]:
            first=2*(r*n+v)+a
            for mid,c in table[first].items():
                second=2*mid+w
                if e in table[second] and c+table[second][e]+1==full:
                    return ((second,e),(first,mid))
        raise AssertionError('no shortest derivation')
    stack=list(reversed(path))
    while stack:
        s,e=stack.pop();yield s//(2*n),s%2
        stack.extend(children(s,e))


def virgin(h):return h%2 if h<=3 else 1-h%2


def inspect(model,table,cost,path,kind):
    p=len(path);h=0;q=4;ops=[];tape={};init={};last={};conf=[]
    for i,(state,b) in enumerate(instructions(model,table,path)):
        if state!=q or h>=p:raise AssertionError('invalid state path')
        if h not in tape:
            if h>0 and b!=virgin(h):raise AssertionError('virgin input mismatch')
            init[h]=b
        elif tape[h]!=b:
            conf.append((last[h],i,h,tape[h]))
        w,d,q=OPS[2*q+b];ops.append((h,w));tape[h]=w;last[h]=i
        h+=1 if d=='R' else -1
    assert h==p and len(ops)==cost
    required={'01':('A','1100'),'001':('D','100'),'0001':('E','?0')}[kind]
    assert q==ord(required[0])-65
    for j,b in enumerate(required[1],1):
        if b!='?' and tape[p-j]!=int(b):conf.append((last[p-j],cost,p-j,tape[p-j]))
    if not conf:
        return ''.join(str(init[-i]) for i in range(1-min(init))),[]
    groups=[];known=set(model.words)
    # In a left-memory inconsistency the disputed cell was on the left of
    # the head for the entire forgotten interval. Track its bit explicitly
    # along every intervening push and pop using both possible predicates.
    for start,end,cell,bit in conf:
        if end-start>12000:continue
        vals={};words=set()
        for i in range(start,end):
            x,w=ops[i];vals[x]=w;nx=ops[i+1][0] if i+1<cost else p
            if nx==cell and i+1==end:continue
            if nx<=cell or nx-cell>128:break
            suffix=''.join(str(vals[j]) for j in range(cell+1,nx))
            if len(suffix)>=4:
                words.update((str(bit)+suffix,str(1-bit)+suffix))
        else:
            extra={w[:j] for w in words for j in range(5,len(w)+1)}-known
            if extra:groups.append((len(extra),max(map(len,extra)),tuple(sorted(words))))
    return None,sorted(set(groups))


def replay(kind,j,u):
    if not u or any(c not in '01' for c in u):raise ValueError('bad witness')
    p=5+2*j; word='1011'+'01'*j+'0'*(len(kind)-1)+'1'
    tape={-i for i,b in enumerate(u) if b=='1'}|{i for i,b in enumerate(word,1) if b=='1'}
    q='E';h=t=0;first=None;low=0
    while t<=1000000:
        if h==p and first is None:first=(t,q,''.join(str(int(h-i in tape)) for i in range(1,5)))
        b=int(h in tape); row=MACHINE.split('_')[ord(q)-65];ins=row[3*b:3*b+3]
        if ins=='---':break
        (tape.add if ins[0]=='1' else tape.discard)(h)
        h+=1 if ins[1]=='R' else -1;q=ins[2];t+=1;low=min(low,h)
    if first is None or t>1000000:raise ValueError('no finite replay')
    when,state,bits=first
    hot={'01':state=='A' and bits=='1100','001':state=='D' and bits.startswith('100'),
         '0001':state=='E' and bits[1]=='0'}[kind]
    if not hot or h!=p+len(kind)-1-5 or q!='C' or t!=when+4+len(kind):raise ValueError('spurious replay')
    return when,t,low


def check_facts(m,tab):
    # Bellman inequalities; enumerate all compatible pushes and pops.
    n=m.n;ct=0
    for q,row in enumerate(MACHINE.split('_')):
        for b in (0,1):
            ins=row[3*b:3*b+3]
            if ins=='---':continue
            w=int(ins[0]);r=ord(ins[2])-65
            for j in range(n):
                lhs=tab[2*(q*n+j)+b]
                if ins[1]=='R':
                    if lhs.get(r*n+m.add[j][w],2)!=1:raise ValueError('direct')
                    ct+=1;continue
                for prev,bit in m.left[j]:
                    for mid,a in tab[2*(r*n+prev)+bit].items():
                        for e,c in tab[2*mid+w].items():
                            if lhs.get(e,a+c+2)>a+c+1:raise ValueError('composition')
                            ct+=1
    return ct


def save(path,doc):
    tmp=path.with_suffix(path.suffix+'.new')
    tmp.write_text(json.dumps(doc,separators=(',',':'))+'\n');os.replace(tmp,path)


def run(args):
    target=[MACHINE,args.kind,args.j0];path=args.checkpoint
    if path.exists():
        doc=json.loads(path.read_text())
        if doc['target']!=target:raise ValueError('target mismatch')
    elif args.check:raise ValueError('missing checkpoint')
    else:
        pats=[''.join(w) for w in itertools.product('01',repeat=args.width)]
        doc=dict(target=target,patterns=pats,round=0)
    for _ in range(1 if args.check else args.rounds):
        patterns=set(doc['patterns']);m=Model(patterns)
        tab=solve_graph(m.add,m.left,args.cap);cost,route=first_goal(m,tab,args.kind,args.j0)
        rd=doc['round'];print('round',rd,'states',m.n,'facts',sum(map(len,tab)),
            'lower cost',cost,'at p',len(route) if route else None,flush=True)
        if args.check:
            if cost!=doc['cost']:raise ValueError('saved cost mismatch')
            print('checked inequalities',check_facts(m,tab))
            if 'witness' in doc:
                j,u=doc['witness'];v=replay(args.kind,j,u);assert v[0]==cost
                print('witness (contact, halt, min head)',v)
            return
        if cost is None or cost>args.trace:
            doc.update(cost=cost);save(path,doc);return
        witness,groups=inspect(m,tab,cost,route,args.kind)
        doc.update(cost=cost)
        if witness is not None:
            j=(len(route)-5)//2;actual=replay(args.kind,j,witness)
            if actual[0]!=cost:raise AssertionError('physical cost mismatch')
            doc['witness']=[j,witness];save(path,doc);print('EXACT',cost,j,witness,actual,flush=True);return
        save(path,doc)
        if not groups:print('no refinable conflict in trace window',flush=True);return
        # On restart recompute this last certified round before taking its step.
        for _,_,group in groups[:args.groups]:patterns.update(group)
        doc=dict(target=target,patterns=sorted(patterns),round=rd+1)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('kind',choices=['01','001','0001']);ap.add_argument('j0',type=int)
    ap.add_argument('checkpoint',type=Path);ap.add_argument('--check',action='store_true')
    ap.add_argument('--width',type=int,default=5);ap.add_argument('--cap',type=int,default=980000)
    ap.add_argument('--trace',type=int,default=40000);ap.add_argument('--rounds',type=int,default=100)
    ap.add_argument('--groups',type=int,default=3);a=ap.parse_args()
    if a.j0<int(a.kind!='01') or a.j0>256 or not 4<=a.width<=12 or min(a.groups,a.rounds,a.cap)<1:
        ap.error('invalid bounds')
    run(a)

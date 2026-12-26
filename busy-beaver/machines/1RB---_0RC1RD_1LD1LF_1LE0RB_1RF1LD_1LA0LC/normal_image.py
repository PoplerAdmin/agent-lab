"""Automata for finite *physical* e=0 sections, normal branch of seed 2968.

Post is sandwiched between debt-bounded and overflow-relaxed finite automata.
Neither side alone is claimed to be exact. State 0 is the DFA initial state.
"""
from collections import deque
from dataclasses import dataclass


@dataclass
class DFA:
    go: list
    end: set

    def accepts(self, w):
        i=0
        for x in w:
            i=self.go[i][int(x)]
        return i in self.end

    def live(self):
        pred=[[] for _ in self.go]
        for i,(j,k) in enumerate(self.go):
            pred[j].append(i); pred[k].append(i)
        live=set(self.end); todo=list(live)
        while todo:
            for j in pred[todo.pop()]:
                if j not in live:
                    todo.append(j); live.add(j)
        return live


def minimize(a):
    """Partition refinement; canonical BFS numbering after quotient."""
    group=[int(i in a.end) for i in range(len(a.go))]
    while True:
        ids={}
        g=[ids.setdefault((g,group[j],group[k]),len(ids)) for g,(j,k) in zip(group,a.go)]
        if len(ids)==len(set(group)):
            break
        group=g
    rep={c:i for i,c in enumerate(g)}
    order=[g[0]]; idx={g[0]:0}; trans=[]; end=set()
    for u,c in enumerate(order):
        i=rep[c]
        if i in a.end:
            end.add(u)
        row=[]
        for j in a.go[i]:
            v=g[j]
            if v not in idx:
                idx[v]=len(order); order.append(v)
            row.append(idx[v])
        trans.append(tuple(row))
    return DFA(trans,end)


def factors_banned(words):
    """The language of words avoiding all the given contiguous factors."""
    prefixes={w[:i] for w in words for i in range(len(w))}|{''}
    p=['']+sorted(prefixes-{''}); bad=len(p); lookup={s:i for i,s in enumerate(p)}
    go=[]
    for s in p:
        row=[]
        for b in '01':
            v=s+b
            if any(v.endswith(w) for w in words):
                row.append(bad)
            else:
                while v not in lookup:
                    v=v[1:]
                row.append(lookup[v])
        go.append(tuple(row))
    return minimize(DFA(go+[(bad,bad)],set(range(bad))))


def image_nfa(a, cap, upper):
    """Output-labelled NFA. No epsilon edges; 'begins' includes p=0 seed."""
    assert cap>=2
    live=a.live()
    seed=('start',); final=('end',)
    states=[]; ids={}; go=[]
    def add(s):
        if s not in ids:
            ids[s]=len(states); states.append(s)
        return ids[s]
    begins=[add(seed),add((0,0,0,0))]
    for s in states:
        edges=[set(),set()]
        if s==seed:
            edges[0].add(add((0,1,0,0)))
        elif s==final:
            pass
        elif len(s)==1:  # pending last sentinel bit
            edges[s[0]].add(add(final))
        else:
            i,p,h,d=s
            if i in a.end and p==0 and d<=2:
                assert not h
                edges[int(d>=1)].add(add((int(d>=2),)))
            for x,j in enumerate(a.go[i]):
                if j not in live:
                    continue
                if p:
                    y=1-h; hn=0; ds=[d+1]
                else:
                    assert not h
                    y=int(d>0); hn=int(x and d<2)
                    lo=max(0,d-1-x)
                    ds=range(lo,cap+2) if d==cap+1 else [lo]
                for dn in ds:
                    if dn<=cap or upper:
                        edges[y].add(add((j,p^x,hn,min(dn,cap+1))))
        go.append(edges)
    return begins,go,ids.get(final,-1)


def determinize(begins,go,end,limit=100000):
    mask=[tuple(sum(1<<j for j in e) for e in row) for row in go]
    start=sum(1<<i for i in begins)
    queue=[start]; ids={start:0}; trans=[]; finish=set()
    for i,s in enumerate(queue):
        if end>=0 and s>>end&1:
            finish.add(i)
        lo=hi=0
        while s:
            v=s&-s; j=v.bit_length()-1; s^=v
            a,b=mask[j];lo|=a;hi|=b
        for v in (lo,hi):
            if v not in ids:
                if len(ids)>=limit:
                    raise ValueError(f'determinization limit {limit}')
                ids[v]=len(queue); queue.append(v)
        trans.append((ids[lo],ids[hi]))
    return minimize(DFA(trans,finish))


def image(a,cap=3,upper=True,limit=100000):
    return determinize(*image_nfa(a,cap,upper),limit)


def difference(a,b):
    """Shortest word of a minus b, or None if included."""
    init=(0,0); queue=deque([init]); pred={init:None}
    while queue:
        s=queue.popleft(); i,j=s
        if i in a.end and j not in b.end:
            w=[]
            while s!=init:
                s,x=pred[s];w.append(str(x))
            return ''.join(w[::-1])
        for x,v in enumerate(zip(a.go[i],b.go[j])):
            if v not in pred:
                pred[v]=s,x; queue.append(v)
    return None


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cap',type=int,default=3);p.add_argument('--depth',type=int,default=1)
    p.add_argument('--limit',type=int,default=100000)
    args=p.parse_args(); a=factors_banned([])
    for i in range(args.depth):
        low=image(a,args.cap,False,args.limit);up=image(a,args.cap,True,args.limit)
        print(f'depth {i+1}: bounded {len(low.go)}, relaxed {len(up.go)}, shortest gap {difference(up,low)!r}',flush=True)
        a=up

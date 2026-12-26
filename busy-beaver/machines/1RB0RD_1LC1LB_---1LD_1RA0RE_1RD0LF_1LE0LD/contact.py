"""Exact first-contact experiment for a marked 0001 born in S (seed 180739).

A finite segment is summarized by its response to each state entering on the
left. Each response either exits back to the left (with state and residual
segment), hits the marked zero in the dangerous state/context, or makes that
hazard impossible. No bound on time spent inside a completed summary.
"""
from collections import deque
from functools import lru_cache

from return_map import MACHINE

ENTER = 'ABDE'  # only states reached by moving right
RIGHT = {q: i for i, q in enumerate(ENTER)}
RULE = { (chr(65+i),b): (int(s[0]),s[1],s[2]) if s!='---' else None
         for i,row in enumerate(MACHINE.split('_'))
         for b,s in enumerate((row[:3],row[3:])) }
# A graph is a tuple of rows in canonical BFS order, initial state 0. Edge
# labels include the exact returned TM state; terminal labels have no target.
SAFE, BAD = ('-',-1), ('!',-1)
COLD = ((SAFE,)*len(ENTER),)


def graph(initial, respond):
    states={initial:0}; raw=[]; queue=deque([initial])
    while queue:
        x=queue.popleft(); row=[]
        for q in ENTER:
            d,y=respond(x,q)
            if d not in '-!':
                if y not in states:
                    states[y]=len(states); queue.append(y)
                y=states[y]
            row.append((d,y))
        raw.append(tuple(row))
    # An environment may make arbitrary queries. Anything unable to reach BAD
    # even in that overapproximation may discard its outgoing/return states.
    rev=[[] for _ in raw]; hot=set()
    for i,row in enumerate(raw):
        for d,j in row:
            if d=='!': hot.add(i)
            elif j>=0: rev[j].append(i)
    queue=deque(hot)
    while queue:
        for i in rev[queue.popleft()]:
            if i not in hot: hot.add(i); queue.append(i)
    if 0 not in hot: return COLD
    cls=[0]*len(raw)
    while True:
        rows=[tuple((d,cls[j]) if j in hot else (BAD if d=='!' else SAFE)
                    for d,j in row) for row in raw]
        part={}; nxt=[part.setdefault(row,len(part)) for row in rows]
        if nxt==cls: break
        cls=nxt
    # Canonical under renaming, including removal of now unreachable classes.
    oldrows={i:r for i,r in zip(cls,rows)}; todo=[cls[0]]; ids={cls[0]:0}; ans=[]
    for i in todo:
        rr=[]
        for d,j in oldrows[i]:
            if j>=0:
                if j not in ids: ids[j]=len(ids); todo.append(j)
                j=ids[j]
            rr.append((d,j))
        ans.append(tuple(rr))
    return tuple(ans)


def base(bits):
    """Summarize the two cells immediately left of p; stop ON ENTRY to p."""
    if len(bits)!=2: raise ValueError('base needs two bits')
    def reply(word,q):
        h=0; seen=set()
        while 0<=h<2:
            key=(q,h,word)
            if key in seen: return SAFE
            seen.add(key)
            op=RULE[q,(word>>h)&1]
            if op is None: return SAFE
            b,d,q=op; word=(word&~(1<<h))|(b<<h); h+=1 if d=='R' else -1
        if h==2: return BAD if q=='E' and not (word&1) else SAFE
        return q,word
    return graph(int(bits[::-1],2),reply)


def probe(q,b,g,r=0):
    """Enter the bit b with g to its right; run to a left exit or terminal."""
    seen=set()
    while (q,b,r) not in seen:
        seen.add((q,b,r)); op=RULE[q,b]
        if op is None: return SAFE
        b,d,q=op
        if d=='L': return q,(b,r)
        q,r=g[r][RIGHT[q]]
        if r<0: return q,r
    return SAFE  # exact internal repeat, hence no first contact hazard


def extend(b,g,r=0):
    if g==COLD: return COLD
    return graph((b,r),lambda x,q: probe(q,x[0],g,x[1]))


def guard(a):
    if a<0: raise ValueError('negative left-pair count')
    # 10 S from the E head towards p, up to but not including first 0 of 0001
    bits='101'+'10'*a+'1'
    g=base(bits[-2:]);
    for bit in bits[-3::-1]: g=extend(int(bit),g)
    return g


def expose(state,b):
    """Expose one previously untouched cell to the left of the active region."""
    q,g=state; d,y=probe(q,b,g)
    if y==-1: return d,None
    b,r=y; ng=extend(b,g,r)
    return ('-',None) if ng==COLD else (d,ng)


def classify(a,left,limit=1000,maxstates=2000):
    """left is near-first, padded by zeros. '?' means resource limit, not safe."""
    state=('E',guard(a)); seen=set()
    for k in range(limit):
        if k>=len(left):
            if state in seen: return '-',k  # translation through virgin zeros
            seen.add(state)
        state=expose(state,int(left[k]) if k<len(left) else 0)
        if state[1] is None: return state[0],k+1
        if len(state[1])>maxstates: break
    return '?',k+1

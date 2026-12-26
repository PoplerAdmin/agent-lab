"""Exact regular-language operations on the seed 180739 section relation.
Words are spatial (left-to-right) rev(L)#S, with finite explicit padding.
No move through the end of either word is supplied by the transducer.
"""
from collections import defaultdict, deque
from itertools import zip_longest

ABC = '01#@%!'
COPY = [('0','0'),('1','1')]
ALT = [('01','10')]


class Relation:
    """A union of copy* pattern copy* branches. List atom means star."""
    def __init__(self,*branches):
        self.edges=[[]]; self.finals=set()
        def node():
            self.edges.append([]);return len(self.edges)-1
        def link(i,j,src,dst):
            labels=list(zip_longest(src,dst,fillvalue='')) or [('','')]
            for k,(a,b) in enumerate(labels):
                n=j if k+1==len(labels) else node()
                self.edges[i].append((a,b,n)); i=n
        for branch in branches:
            i=node();link(0,i,'','')
            for atom in (COPY,*branch,COPY):
                j=node()
                if isinstance(atom,list):
                    for a,b in atom:link(i,i,a,b)
                    link(i,j,'','')
                else:link(i,j,*atom)
                i=j
            self.finals.add(i)

START=Relation(
    [('0','1'),[('01','01')],('#','01@')],
    [('011','%110'),ALT,('#','')],
    [('111','0110'),ALT,('#','@0')])
SWEEP=Relation([('@',''),[('10','01'),('01','10')],('','@')], [('%','%')])
END=Relation(
    [('@11','#')], [('@000','#1')],
    [('110','#1111'),[('1','1')],('@001','')],
    [('010','10#11'),[('1','1')],('@001','')],
    [('00','0!1111'),[('1','1')],('@001','')], [('%','#')])


class NFA:
    def __init__(self):
        self.rows=[defaultdict(set)]; self.fin=set()
    def node(self):
        self.rows.append(defaultdict(set));return len(self.rows)-1
    def edge(self,i,ch,j): self.rows[i][ch].add(j)
    def word(self,i,w):
        for ch in w:
            j=self.node();self.edge(i,ch,j);i=j
        return i
    def star(self,i,words):
        # Fresh loop site: concatenation of adjacent stars must not mix them.
        j=self.node(); self.edge(i,'',j)
        for w in words:self.edge(self.word(j,w),'',j)
        return j
    def dfa(self,cap):
        # Trim dead configurations before powerset construction.
        rev=[[] for _ in self.rows]
        for i,row in enumerate(self.rows):
            for s in row.values():
                for j in s:rev[j].append(i)
        hot=set(self.fin); todo=list(hot)
        for i in todo:
            for j in rev[i]:
                if j not in hot: hot.add(j);todo.append(j)
        def close(s):
            t=list(s)
            for i in t:
                for j in self.rows[i].get('',()):
                    if j in hot and j not in s:s.add(j);t.append(j)
            return frozenset(i for i in s if i in self.fin or any(self.rows[i].get(c) for c in ABC))
        ids={}; states=[];rows=[];fin=set()
        def idof(s):
            if s not in ids:
                if len(states)>=cap: raise OverflowError('powerset cap')
                ids[s]=len(states);states.append(s)
            return ids[s]
        idof(close({0}) if 0 in hot else frozenset())
        for i,s in enumerate(states):
            row=defaultdict(set)
            if self.fin & s:fin.add(i)
            for j in s:
                for c,inds in self.rows[j].items():
                    if c:row[c].update(inds & hot)
            rows.append({c:idof(close(dest)) for c,dest in row.items() if dest})
        return minimize(rows,fin)


def minimize(rows,fin):
    # Input trimmed; missing edges lead to a common implicit dead state.
    if not fin:return ([{}], set())
    cls=[int(i in fin) for i in range(len(rows))]
    while True:
        tab={}; new=[]
        for i,r in enumerate(rows):
            sig=(i in fin,tuple(cls[r[c]] if c in r else -1 for c in ABC))
            new.append(tab.setdefault(sig,len(tab)))
        if new==cls:break
        cls=new
    reps={j:i for i,j in enumerate(cls)};ids={cls[0]:0};todo=[cls[0]];rr=[];ff=set()
    for i,c in enumerate(todo):
        r={}; old=reps[c]
        if old in fin:ff.add(i)
        for a in ABC:
            if a in rows[old]:
                d=cls[rows[old][a]]
                if d not in ids:ids[d]=len(todo);todo.append(d)
                r[a]=ids[d]
        rr.append(r)
    return rr,ff


def language(*branches,cap=50000):
    n=NFA()
    for seq in branches:
        i=n.word(0,''); j=n.node();n.edge(i,'',j);i=j
        for atom in seq:i=n.star(i,atom) if isinstance(atom,list) else n.word(i,atom)
        n.fin.add(i)
    return n.dfa(cap)


def contains(d,w):
    rows,fin=d;i=0
    for c in w:
        i=rows[i].get(c,-1)
        if i<0:return False
    return i in fin


def shortest(d):
    rows,fin=d; prev={0:None}; todo=[0]
    for i in todo:
        if i in fin:
            w=[]
            while prev[i] is not None:i,c=prev[i];w.append(c)
            return ''.join(reversed(w))
        for c,j in rows[i].items():
            if j not in prev:prev[j]=i,c;todo.append(j)
    return None


def image(d,fst,back,cap):
    rows,fin=d;n=NFA(); ids={(0,0):0};todo=[(0,0)]
    for k,(i,u) in enumerate(todo):
        if i in fin and u in fst.finals:n.fin.add(k)
        for a,b,v in fst.edges[u]:
            if back:a,b=b,a
            j=rows[i].get(a,-1) if a else i
            if j<0: continue
            pair=j,v
            if pair not in ids:
                if len(todo)>=8*cap:raise OverflowError('product cap')
                ids[pair]=n.node();todo.append(pair)
            n.edge(k,b,ids[pair])
    return n.dfa(cap)


def section(d,back=False,cap=50000):
    for fst in ((END,SWEEP,START) if back else (START,SWEEP,END)):
        d=image(d,fst,back,cap)
    return d

BITS=['0','1']
UNIVERSE=language([BITS,'#',BITS]); HALT=language([BITS,'!',BITS]); BLANK=language([['0'],'1001#1',['0']])


def intersect(d,e):
    r,f=d;rr,ff=e; todo=[(0,0)]; ids={todo[0]:0}; rows=[];fin=set()
    for k,(i,j) in enumerate(todo):
        row={};rows.append(row)
        if i in f and j in ff:fin.add(k)
        for c in r[i].keys() & rr[j].keys():
            t=r[i][c],rr[j][c]
            if t not in ids:ids[t]=len(ids);todo.append(t)
            row[c]=ids[t]
    n=NFA();n.rows=[{c:{j} for c,j in row.items()} for row in rows];n.fin=fin
    return n.dfa(len(rows)+2)


def target(name):
    # A birth parent: (10)^a 110 U on left, 001 V on right.
    # a != 1 and U not starting 110 are distinguished to test observed births.
    if name=='halt':return HALT
    if name=='all':return UNIVERSE
    if name=='blank':return BLANK
    if name=='birth':return language([BITS,'011',['01'],'#001',BITS])
    if name=='a0':return language([BITS,'011#001',BITS])
    if name=='a2+':return language([BITS,'0110101',['01'],'#001',BITS])
    if name=='not110':return language(*[[BITS,u+'01101#001',BITS] for u in ['0','01','111']])
    if name.startswith('left='):
        u=name.split('=')[1];return language([BITS,u[::-1]+'01101#001',BITS])
    raise ValueError('bad target')


if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('name');ap.add_argument('depth',type=int)
    ap.add_argument('--forward',action='store_true');ap.add_argument('--cap',type=int,default=20000)
    a=ap.parse_args();d=target(a.name)
    for t in range(a.depth+1):
        w=shortest(d);print(t,'states',len(d[0]),'shortest',w,flush=True)
        if w is None or t==a.depth:break
        d=section(d,not a.forward,a.cap)

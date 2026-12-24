"""Finite checks of the word lemmas; full proof in NOTES.md."""
from collections import Counter
from random import Random
from return_map import advance, v2
from verify import Raw, decoded


def verdict(L,S):
    W=L>>(2*(v2(3*L+1)//2))
    if W&1 and not W&4: return False
    T=S if not W&1 else 2*S
    last=penult=0
    while T%4 in (1,2): penult,last=last,T%4; T>>=2
    return T%8==4 and (penult,last)==(2,1)


def marks(S,x):
    return {x+3+i for i in range(S.bit_length()) if ((S>>i)&15)==8}


def birth(L,S):
    return ((L>>(2*(v2(3*L+1)//2)))&7)==3 and S%8==4


def twice(L,S):
    r=v2(3*L+1)//2; k=v2(3*S+1)//2
    W=L>>(2*r); V=W|1; d=v2(3*V+1)//2
    return not W&1 and V>>(2*d)&7==3 and (S>>(2*k))%32==19


def check(L,S):
    A=advance(L,S)
    assert verdict(L,S)==(A.case=='HALT')
    if A.case=='HALT': return 'halt'
    old=marks(S,0); new=marks(A.S,A.dx)
    assert new-old==({2} if birth(L,S) else set())
    assert birth(A.L,A.S)==twice(L,S)
    if twice(L,S):
        B=advance(A.L,A.S); r=v2(3*L+1)//2; k=v2(3*S+1)//2
        V=(L>>(2*r))|1; d=v2(3*V+1)//2; a=r+k+d+1
        assert B.L==V>>(2*d+3)
        rep=(4**(a+1)-1)//3
        assert B.S==1+2*rep+(S>>(2*k+2))*(2*4**(a+1))
    return A.case


def raw_contact(L,a,limit=10000):
    S=int(('1'+'10'*(a+1)+'001')[::-1],2); p=2*a+5
    raw=Raw('E',decoded(L,S,0)); outcome=None
    for _ in range(limit):
        if raw.h==p:
            outcome=(raw.q=='E' and p-2 not in raw.ones)
            break
        ins=raw.rules[raw.q,int(raw.h in raw.ones)]
        if ins=='---': return 'earlier'
        getattr(raw.ones,'add' if ins[0]=='1' else 'discard')(raw.h)
        raw.h+=1 if ins[1]=='R' else -1; raw.q=ins[2]
    if outcome is None: return 'limit'
    event=raw.next_event(20)
    assert (event=='halt')==outcome
    if outcome: assert raw.h==p-2
    return event

if __name__=='__main__':
    cs=Counter(check(l,s) for l in range(64) for s in range(256))
    rng=Random(180739)
    for _ in range(2048):
        r,k=rng.randrange(25),rng.randrange(25)
        L=(rng.getrandbits(40)*8+2)*4**r+(4**r-1)//3
        S=(rng.getrandbits(40)*32+19)*4**k+(4**k-1)//3
        assert twice(L,S); cs[check(L,S)]+=1
    print('word checks',sum(cs.values()),dict(sorted(cs.items())))
    contacts=Counter(raw_contact(l,a) for l in range(512) for a in range(1,4))
    assert contacts['turn'] and contacts['halt'] and not contacts['limit']
    print('raw contacts',dict(sorted(contacts.items())))

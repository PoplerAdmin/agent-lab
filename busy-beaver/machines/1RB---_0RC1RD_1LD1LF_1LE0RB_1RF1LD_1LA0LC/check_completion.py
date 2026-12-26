"""Verify distances, bounded-weight controls and raw right-cylinder classifications."""
from collections import deque
from itertools import product
from random import Random

from check_sweep import at_next_frontier, word
from check_language import TABLE
from completion import boundary, cutoff, distance, two_ones_c, witness
from quotient import _ones_on_tape, _zero_one_pairs, scan


def replay(s, rle):
    for b,n in rle:
        assert s[0] != 'A'
        s = _ones_on_tape(s,2*n) if b=='0' else _zero_one_pairs(s,n)
    return s


def bfs(s, budget=None):
    # No formula, greedy steering or heuristic. Unit edges through a quotient.
    if s[0] == 'A':
        return 0
    queue = deque([(0,s,budget)])
    seen = {(s,budget)}
    while queue:
        t,s,left = queue.popleft()
        for x in (0,1):
            if x and left == 0:
                continue
            nxt = boundary(s,x)
            if nxt[0] == 'A':
                return t+1
            k = None if left is None else left-x
            if (nxt,k) not in seen:
                seen.add((nxt,k)); queue.append((t+1,nxt,k))
    raise AssertionError('empty search')


def length(runs):
    return sum(n for _,n in runs)


def states():
    rng = Random(2968)
    nbell = nshort = nbudget = 0
    for l,z in ([(l,z) for l in range(4,85) for z in range(17)] +
                [(2**k + rng.getrandbits(k),rng.getrandbits(k)) for k in (16,64,511,1024) for _ in range(40)]):
        for q in 'CEDF':
            s=q,l,z
            d=distance(*s)
            assert d==1+min(distance(*boundary(s,x)) for x in (0,1))
            w=witness(*s)
            assert length(w)==d and sum(n for b,n in w if b=='1')<=4 and replay(s,w)[0]=='A'
            nbell+=1
            if l<=30 and z<=6:
                assert bfs(s)==d
                nshort+=1
        s='C',l,z; w=two_ones_c(l,z)
        assert sum(n for b,n in w if b=='1')==2 and replay(s,w)[0]=='A'
        if l<=30 and z<=6:
            assert bfs(s,2)==length(w)
            nbudget+=1
    print(f'Bellman + constructive RLE: {nbell} states; {nshort} exact BFS, {nbudget} two-one BFS')


def direct(w,e):
    tape={i for i,b in enumerate(word(w,e)) if b=='1'}
    return at_next_frontier(TABLE,tape,0,100000)[2]


def cylinders():
    # Whole-cube literal outcomes computed once per word; include already-hit suffixes.
    nword=ncut=0
    for n in range(13):
        for e in (False,True):
            hit=set()
            for bits in product('01',repeat=n):
                w=''.join(bits)
                if direct(w,e):
                    hit.add(w)
                nword+=1
            for k in range(n+1):
                counts={}
                for w in hit:
                    suffix=w[n-k:]
                    counts[suffix]=counts.get(suffix,0)+1
                for bits in product('01',repeat=k):
                    suffix=''.join(bits); s=scan(reversed(suffix),e); m=n-k
                    c=counts.get(suffix,0)
                    assert (c>0)==(m>=distance(*s))
                    assert (c==1<<m)==(s[0]=='A')
                    ncut+=1
    # Sharp cap at minimum length: verify by raw TM on ALL 9-bit prefixes.
    weights=[sum(bits) for bits in product((0,1),repeat=9)
             if direct(''.join(map(str,bits))+'11',False)]
    assert min(weights)==4
    # Fixed unrestricted cost 8, sparse costs grow; tiny instances vs BFS.
    for h in range(10):
        a=4*h+1; s=scan(iter('0'*a+'1'+'0'*(a+1)+'1'))
        assert s==('C',16*h+14,2) and distance(*s)==8
        assert length(two_ones_c(*s[1:]))==10*h+27
        if h<3:
            assert bfs(s,3)>=4*h+7
    print(f'literal TM: {nword} words, {ncut} all/mixed/none cylinders; width-9 suffix 11: min ones {min(weights)}')


if __name__=='__main__':
    states(); cylinders()

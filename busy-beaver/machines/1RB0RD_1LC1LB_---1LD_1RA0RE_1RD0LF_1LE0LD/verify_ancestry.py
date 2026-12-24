"""Physical checks of the seed-180739 01/001/0001 genealogy. No PDS/search imports."""
from collections import Counter, deque
from random import Random
from return_map import MACHINE, advance, v2
from verify import Raw, decoded


def marks(s, x, k):
    return {x+3+i for i in range(s.bit_length()) if s>>i & ((2<<k)-1) == (1<<k)}


def raw_section(raw, cap):
    first = {}; history = deque(maxlen=3)
    for _ in range(cap+1):
        q,h,u = raw.q,raw.h,raw.ones
        if h not in first:
            first[h] = q, ''.join('1' if h-i in u else '0' for i in range(1,5)), raw.t
        b = int(h in u); ins = raw.rules[q,b]
        if ins == '---':return True, first
        history.append(q+str(b)); (u.add if ins[0]=='1' else u.discard)(h)
        raw.q = ins[2]; raw.h += 1 if ins[1]=='R' else -1; raw.t += 1
        if list(history)==['D1','E1','F0']:return False,first
    raise AssertionError('raw section cap (not a conclusion)')


def test_section(l,s,count):
    raw=Raw('E',decoded(l,s,0)); m=advance(l,s); halt,first=raw_section(raw,m.dt+1)
    assert (raw.q,raw.t,raw.h)==('C' if halt else 'E',m.dt,m.dx)
    if halt:
        end=raw.h+5
        for k,(q,bits,remaining) in enumerate([('A','1100',6),('D','100',7),('E','00',8)],1):
            # Before E the nearest bit is 0 (D1); its second bit must also be 0.
            p=end-k; assert p in marks(s,0,k)
            state,word,t=first[p]; assert state==q and word.startswith(bits) and raw.t-t==remaining
        count['halt']+=1
        return
    for k in (1,2,3):
        old=marks(s,0,k); new=marks(m.S,m.dx,k)
        # A surviving zero is never read. For a 110 insertion, coordinates are
        # relative to the NEW E head. The last zero may join an old suffix.
        kept={p for p in old if p not in first}
        born=set()
        if m.case=='110':
            a=v2(3*l+1)//2
            if k==1:born.update(m.dx+5+2*j for j in range(a))
            if s % (1<<k) == 1<<(k-1):born.add(m.dx+5+2*a)
        assert not (kept & born) and new==kept|born, (l,s,k,new,kept,born)
        count['born'+str(k)]+=len(born)
    count['return']+=1


def coupled(u, j, k, rng):
    # A literal raw pair, not an evaluation of 'advance'. We do not assume
    # contact must occur before the cutoff; report unresolved pairs as such.
    p=2*j+5; tail='0'*k+'1'+format(rng.getrandbits(24),'024b')
    guard='1011'+'01'*j
    assert len(guard)==p-1
    left={-i for i in range(u.bit_length()) if u>>i&1}
    a=Raw('E',left|{i for i,b in enumerate(guard+tail,1) if b=='1'})
    b=Raw('E',left|{i for i,c in enumerate(guard+'01',1) if c=='1'})
    def move(raw):
        ins=raw.rules[raw.q,int(raw.h in raw.ones)]
        if ins=='---':return False
        (raw.ones.add if ins[0]=='1' else raw.ones.discard)(raw.h)
        raw.q=ins[2];raw.h+=1 if ins[1]=='R' else -1;raw.t+=1;return True
    for _ in range(6000):
        assert a.h==b.h and a.q==b.q
        if a.h==p:
            word=''.join(str(int(p-i in a.ones)) for i in range(1,5))
            trigger=(a.q=='A' and word=='1100' if k==1 else
                     a.q=='D' and word.startswith('100') if k==2 else
                     a.q=='E' and word[1]=='0')
            if trigger:
                for _ in range(5+k):assert move(a)
                assert not move(a) and a.q=='C' and a.h==p+k-5
            return 'hot'+str(k) if trigger else 'other contact'
        assert (a.h in a.ones)==(b.h in b.ones)
        aa=move(a);bb=move(b);assert aa==bb
        if not aa:return 'earlier halt'
    return 'unresolved'


def main():
    c=Counter();rng=Random(180739)
    for l in range(64):
        for s in range(128):test_section(l,s,c)
    for _ in range(1000):
        a=rng.randrange(32); l=(((rng.getrandbits(25)<<3)|3)<<(2*a))|((4**a-1)//3)
        test_section(l,rng.getrandbits(32),c)
    print('raw sections',dict(sorted(c.items())))
    assert min(c['born'+str(k)] for k in (1,2,3))>0 and c['halt']>0
    checks=Counter(coupled(rng.getrandbits(40),rng.randrange(int(k!=1),8),k,rng)
                   for k in (1,2,3) for _ in range(1000))
    # This U is nearest-first 0100000000, followed by zeros. A REAL dangerous
    # triple contact is a positive control, not a reachable blank-tape birth.
    assert coupled(2,1,3,rng)=='hot3'
    print('paired first-visit checks',dict(sorted(checks.items())), 'positive 0001 control PASS')

if __name__=='__main__':main()

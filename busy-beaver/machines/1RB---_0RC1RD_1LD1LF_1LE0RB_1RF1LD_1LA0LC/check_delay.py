"""Exact checks of DELAY.md. See the two build/run commands there."""
from itertools import groupby, product
from pathlib import Path
from subprocess import run
import sys

from delay import family, pulse, reservoir
from quotient import scan_runs, _ones_on_tape
from sweep import sweep


def column(s, m):
    # v2(N(k)) exactly m, without using the claimed column pattern to check it.
    return ((2**m-s.event(0)[0]) % 2**(m+1))//2


def runs(w):
    return [(c,len(list(g))) for c,g in groupby(reversed(w))]


def normalized():
    total=0
    for n in range(12):
        for bits in product('01',repeat=n):
            w=''.join(bits)
            v,_=reservoir(w)
            p=w.count('1')%2
            a=sum(w[j:].count('1')%2 for j in range(n))
            assert v.count('1') == 2*a-w.count('1')//2
            # Narrowest width >= n that fits this return.
            width=max(n,len(v)-2-p)
            r=sweep(w.ljust(width,'0'))
            assert (r.data,r.head,r.extra,r.overflows)==(v.ljust(width+2+p,'0'),-2-2*p,False,0)
            total+=1
    for t in range(11):
        rows=pulse(t)
        assert [reservoir(w)[0] for w in rows[:-1]]==rows[1:]
    return total


def literal(binary):
    cases=[]
    for t in range(6):
        traces=[''.join(bits) for bits in product('01',repeat=t)] if t<=3 else ['01'*(t//2)+'0'*(t%2)]
        for trace in traces:
            for prefix in ('','10100') if t<=2 else ('10100',):
                s=family(trace,prefix)
                for m in ((1,2,3,4) if t<=2 else (1,2)):
                    k=column(s,m)
                    _,_,e=s.event(k)
                    j0,h=s.stable(k)
                    threshold=(e+1)//2-s.gap
                    for j in {0,max(0,threshold-1),max(0,threshold),j0,j0+3}:
                        w=s.word(j,k)
                        assert w.startswith(prefix)
                        end=s.left+'0'*(s.gap+j)+s.right+'0'*(s.blanks+k)
                        cases.append((trace,w,end,2*len(s.left)-1,
                                      m%2==0 and 2*(s.gap+j)>=e, h if j>=j0 else None))
    vals=run([binary],input=''.join(f'{len(tr)} {w}\n' for tr,w,*_ in cases),
             text=True,capture_output=True,check=True).stdout.splitlines()
    ticks=halters=controls=marked=0
    for case,line in zip(cases,vals,strict=True):
        tr,w,end,pos,hit,verdict=case
        t,seen,row,kind,head=line.split(); h=kind=='H'
        assert kind in ('H','R') and (seen,row)==(tr or '-',end), (tr,w,line)
        assert (h and int(head)==pos)==hit
        assert verdict is None or h==verdict
        halters+=h; marked+=hit; controls+=verdict is False; ticks+=int(t)
    print(f'literal TM: {len(cases)} words, {ticks} individual transitions, {halters} undefined, '
          f'{marked} at marked cell, {controls} guaranteed-return controls')


def huge():
    cases=0
    for trace,prefix in [('', '0'),('101011','001010'),('000001','111'),('011010101','0011')]:
        s=family(trace,prefix)
        for exponent in (1,2,3,4,5,7,8,10,16,31,80,511,512,1024):
            k=column(s,exponent)
            n,m,e=s.event(k)
            assert m==exponent and n == 2*k+s.event(0)[0]
            rev=[('0',s.blanks+k)]+runs(s.right)
            state=scan_runs(rev)
            assert state[0]=='E'
            assert _ones_on_tape(state,e-1)[0]=='D' and _ones_on_tape(state,e)[0]=='F'
            j0,h=s.stable(k)
            for j in (j0,j0+19):
                actual=scan_runs(rev+[('0',s.gap+j)]+runs(s.left))[0]=='A'
                assert actual==h
                cases+=1
    print(f'run-coded quotient: {cases} stable outcomes; both sides of every F-event checked, max valuation 1024')


if __name__=='__main__':
    print(f'normal map: {normalized()} narrow-width comparisons, pulse identities through depth 10')
    literal(str(Path(sys.argv[1]).resolve()))
    huge()

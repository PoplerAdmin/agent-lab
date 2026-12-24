"""Generate the 01-ancestor cut certificate. See ANCESTRY.md.
The right-hand buffer is a single periodic ray, with a query whenever it
exits the left edge. All original candidate positions are tested together.
"""
import argparse
from functools import lru_cache
import gzip
import json
from pathlib import Path
import cut_search as cuts
from return_map import MACHINE

TAG = 'original-01-first-visit-v1'


@lru_cache(maxsize=None)
def query(q, tape, hi):
    h = 0
    seen = set()
    while h >= 0:
        if h > hi:
            hi = h
            b = h%2 if h<=3 else 1-h%2
            tape |= b<<h
            if h>=5 and h%2 and q=='A':
                if (tape>>(h-4))&15 == 12:
                    return '!', 0, 0
                if (tape>>(h-5))&31 == 21:
                    return '-', 0, 0  # 28-step exact glide, ANCESTRY.md
            if h>=4 and (q=='D' or (q=='E' and not b)):
                return '-', 0, 0
        key = q,tape,h,hi
        if key in seen:
            return '-', 0, 0
        if len(seen)>=100000 or hi>512:
            raise OverflowError('unclassified right excursion')
        seen.add(key)
        op = cuts.RULE[q, (tape>>h)&1]
        if op is None:
            return '-', 0, 0
        w,d,q = op
        tape = (tape & ~(1<<h)) | (w<<h)
        h += 1 if d=='R' else -1
    return q,tape,hi


def initial(B, H, cap):
    start = tuple(sorted({query('E',b,0) for b in (0,1)}))
    def moves(state):
        heads,hist,rem = state
        by = {}; ok = False
        for q,t,hi in heads:
            if q=='!':
                ok = True
                continue
            if q=='-' or rem==0:
                continue
            for r,hh in H.replies(hist,q):
                dest = query(r,t,hi)
                if dest[0]!='-':
                    by.setdefault((cuts.TOKEN[q,r],hh),set()).add(dest)
        return ok, [(tok,(tuple(sorted(heads)),hh,rem-1)) for (tok,hh),heads in by.items()]
    return cuts.build((start,(),B),moves,cap)


def generate(B, path, cap=85000, depth=30):
    target = [MACHINE,TAG,B]
    if path.exists():
        with gzip.open(path,'rt') as f:
            doc=json.load(f)
        if doc['target']!=target:
            raise ValueError('wrong checkpoint target')
        ban={tuple(w) for w in doc['ban']}; chain=doc['chain']
        rows,fin=chain[-1]; K=tuple(map(tuple,rows)),frozenset(fin)
    else:
        ban=cuts.local_rules(3); chain=[]
        K=initial(B,cuts.Avoid(ban),cap)
        chain.append([K[0],sorted(K[1])])
    H=cuts.Avoid(ban)
    while True:
        d=len(chain)-1
        cuts.dump(str(path),dict(target=target,ban=sorted(ban),chain=chain))
        print('cut',d,'states',len(K[0]),'accepting',len(K[1]),flush=True)
        if not K[1]:return
        if 0 in K[1] or d>=depth:
            raise RuntimeError('empty trace admitted or depth limit; NOT an exclusion')
        K=cuts.lift(K,H,B,cap)
        chain.append([K[0],sorted(K[1])])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('B',type=int);p.add_argument('checkpoint',type=Path)
    p.add_argument('--cap',type=int,default=85000);p.add_argument('--depth',type=int,default=30)
    a=p.parse_args()
    if a.B<0:p.error('negative bound')
    generate(a.B,a.checkpoint,a.cap,a.depth)

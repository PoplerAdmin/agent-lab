"""Counterexample-guided first-contact search. Save any new sound crossing
rules and actual counterexamples after each round, never a guessed exclusion.
All words printed in the certificate are jointly checked by check_contact.py.
"""
import argparse
import json
import os
from crossing import Avoid, can_hit, cell, local_rules, normalize, prove_batch, replay, show, tokens


def includes(w,ban):
    return any(w[i:j] in ban for i in range(len(w)) for j in range(i+1,len(w)+1))


def save(path,doc):
    with open(path+'.new','w') as f: json.dump(doc,f,sort_keys=True,indent=1); f.write('\n')
    os.replace(path+'.new',path)


def solve(a,prefix,path,steps,k,maxlen,maxpool):
    if os.path.exists(path):
        with open(path) as f: doc=json.load(f)
        if (doc['a'],doc['prefix'])!=(a,prefix): raise ValueError('checkpoint for different target')
        ban={tokens(v) for v in doc['forbid']}
        pool={tokens(v) for v in doc['pool']}
        pos={tokens(v):b for v,b in doc['pos'].items()}; base=doc['round']
        if doc['verdict']!='pending': print('already',doc['verdict']); return
    else:
        ban=local_rules(k); pool=set(); pos={():''}; base=0
    def ck(i,verdict='pending',witness=None):
        save(path,dict(a=a,prefix=prefix,round=i,verdict=verdict,witness=witness,
                       forbid=sorted(show(w) for w in ban),pool=sorted(show(w) for w in pool),
                       pos={show(w):b for w,b in pos.items()}))
    for i in range(base+1,base+steps+1):
        H=Avoid(ban); verdict,n,qs=can_hit(H,a,prefix)
        if verdict=='unknown': ck(i-1); print('right product cap'); return
        if verdict=='excluded': ck(i,'excluded'); print('EXCLUDED',n); return
        query=tokens(' '.join(qs))
        if query in pos:
            ck(i,'witness',prefix+pos[query]); print('WITNESS',prefix+pos[query]); return
        pool.add(query)
        good,edges=prove_batch(ban,pool)
        # Most impossible long traces contain a much shorter impossible
        # factor. Generalize only after a fresh one-cell infeasibility test.
        if good:
            test=Avoid(normalize(ban|good)); mini=set()
            for w in good:
                small=[]
                for size in range(1,len(w)+1):
                    for j in range(len(w)-size+1):
                        part=w[j:j+size]
                        if not includes(part,mini) and cell(test,part) is None:
                            mini.add(part); small.append(part)
                    if small: break
            good|=mini
        ban=normalize(ban|good)
        # Propagate known finite witnesses up the dependency DAG where possible.
        change=True
        while change:
            change=False
            for w,(b,u) in edges.items():
                if w not in pos and u in pos:
                    bits=str(b)+pos[u]
                    if not replay(w,bits): raise AssertionError('bad finite witness')
                    pos[w]=bits; change=True
        wanted=pool|{u for b,u in edges.values()}
        pool={w for w in wanted if w not in pos and not includes(w,ban)}
        print(f'round={i} forbidden={len(ban)} proved={len(good)} positive={len(pos)} open={len(pool)} '
              f'longest={max(map(len,pool),default=0)} query={show(query)}',flush=True)
        ck(i)
        if len(pool)>maxpool or max(map(len,pool),default=0)>maxlen:
            print('worklist cap (not a verdict)'); return

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('a',type=int); ap.add_argument('prefix'); ap.add_argument('checkpoint')
    ap.add_argument('--rounds',type=int,default=100); ap.add_argument('--k',type=int,default=2)
    ap.add_argument('--maxlen',type=int,default=120); ap.add_argument('--maxpool',type=int,default=256)
    args=ap.parse_args(); solve(args.a,args.prefix,args.checkpoint,args.rounds,args.k,args.maxlen,args.maxpool)

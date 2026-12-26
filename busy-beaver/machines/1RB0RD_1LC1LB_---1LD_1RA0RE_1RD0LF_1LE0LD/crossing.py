"""Solve/refine a finite left-boundary trace query for seed 180739.

A forbidden word is a *contiguous* sequence of completed (call,return) pairs.
Certificate condition: no forbidden word is produced by one arbitrary cell
whose deeper neighbor avoids all forbidden words. Sound by induction on the
maximum number of cells visited by a finite realization. Finite positive
witnesses give concrete bits, rightmost first, not a conjectured oracle.
"""
from collections import deque
from functools import lru_cache
from interface import CALL, SIG, TOKEN, can_hit, closure
from contact import RULE, ENTER


def show(word): return ' '.join(''.join(SIG[t]) for t in word)

def tokens(text): return tuple(TOKEN[tuple(t)] for t in text.split())

class Avoid:
    def __init__(self,ban):
        self.ban=frozenset(ban); pref={()}
        for w in ban: pref.update(w[:i] for i in range(1,len(w)))
        self.trans={}
        for h in pref:
            for t in range(len(SIG)):
                s=h+(t,)
                while s not in pref and s not in self.ban: s=s[1:]
                # If a forbidden proper suffix is also a prefix of a different
                # rule, do not miss it. normalize() keeps ban substring-free.
                if s not in self.ban: self.trans[h,t]=s
        self.pref=pref

    def replies(self,h,q):
        return [(p,self.trans[h,t]) for p in ENTER if (h,t:=TOKEN[q,p]) in self.trans]


def normalize(words):
    out=set()
    for w in sorted(set(words),key=lambda w:(len(w),w)):
        if not w: raise ValueError('empty word cannot be forbidden')
        if not any(w[i:j] in out for i in range(len(w)) for j in range(i+1,len(w)+1)):
            out.add(w)
    return out


def local_rules(k):
    words=closure(k).words
    return {h+(t,) for h in words if len(h)<k for t in range(len(SIG))
            if h+(t,) not in words and (h+(t,))[1:] in words}


def cell(H,word):
    """Shortest hidden trace accepted by H implementing word, or None.

    Maintain the position in the requested word, cell content, machine state
    and the state of the hidden interface. Returning to the caller costs zero
    hidden events; an excursion into H costs one. Initial bit is existential.
    """
    if not word: return 0,()
    q=SIG[word[0]][0]
    start=[(0,b,q,()) for b in (0,1)]; dist={s:0 for s in start}; prev={}; todo=deque(start)
    while todo:
        cur=todo.popleft(); i,b,q,h=cur; cost=dist[cur]; op=RULE[q,b]
        if op is None: continue
        w,d,r=op
        if d=='R':
            if SIG[word[i]][1]!=r: continue
            if i+1==len(word):
                ans=[]; s=cur
                while s in prev:
                    s,t=prev[s]
                    if t is not None: ans.append(t)
                return s[1],tuple(reversed(ans))
            nxt=(i+1,w,SIG[word[i+1]][0],h)
            if cost<dist.get(nxt,1<<60):
                dist[nxt]=cost; prev[nxt]=(cur,None); todo.appendleft(nxt)
        else:
            for p,hh in H.replies(h,r):
                nxt=(i,w,p,hh)
                if cost+1<dist.get(nxt,1<<60):
                    dist[nxt]=cost+1; prev[nxt]=(cur,TOKEN[r,p]); todo.append(nxt)
    return None


def replay(word,bits):
    tape=list(map(int,bits)); used=0
    for t in word:
        q,p=SIG[t]; i=0; seen=set()
        while 0<=i<len(tape):
            key=(i,q,tuple(tape))
            if key in seen: return False
            seen.add(key); used=max(used,i+1)
            op=RULE[q,tape[i]]
            if op is None: return False
            tape[i],d,q=op; i+=1 if d=='L' else -1
        if i!=-1 or q!=p: return False
    return True


def prove_batch(assume,candidates):
    # Greatest jointly inductive subset of candidates (relative to already
    # certified assumptions). Removed candidates carry a possible child trace.
    cand=set(candidates)-set(assume); removed={}
    while cand:
        full=normalize(assume|cand); H=Avoid(full)
        drop={w:r for w in sorted(cand,key=lambda w:(len(w),w)) if (r:=cell(H,w)) is not None}
        if not drop: break
        removed.update(drop); cand-=drop.keys()
    return cand,removed

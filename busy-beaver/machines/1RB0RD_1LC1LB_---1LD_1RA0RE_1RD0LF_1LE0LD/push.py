"""Weighted pushdown relaxation of a newborn 0001 query (see PUSH.md).
A left-stack suffix automaton is finite; the full right stack is exact.
A first-pop summary is weighted by maximum distance travelled left of its
entry site, independent of elapsed time. Refinement is heuristic; bounds are
checked independently. Nearest-first U=110..., a=1 throughout this file.
"""
import argparse, gzip, heapq, json, os
from collections import defaultdict
from itertools import product
from return_map import MACHINE

OPS=[(int(op[0]),op[1],ord(op[2])-65) if op!='---' else None
     for row in MACHINE.split('_') for op in (row[:3],row[3:])]
# At head x=0 the cell is U[0]=1, next six cells = guard; p=7.
WORD='1101101'

class Memory:
    def __init__(self,patterns):
        pref={'','0','1','00','01','10','11'}
        for w in patterns:
            if any(c not in '01' for c in w):raise ValueError('bad pattern')
            pref.update(w[:i] for i in range(1,len(w)+1))
        self.words=sorted(pref,key=lambda w:(len(w),w)); ids={w:i for i,w in enumerate(self.words)}
        self.add=[];self.pred=[[] for _ in ids]
        for i,w in enumerate(self.words):
            row=[]
            for b in (0,1):
                u=w+str(b)
                while u not in ids:u=u[1:]
                j=ids[u];row.append(j);self.pred[j].append((i,b))
            self.add.append(row)
        self.n=len(ids)
        self.init=sorted({self.add[self.add[i][0]][1] for i in range(self.n)}) # nearest first 10
        self.goal={i for i,w in enumerate(self.words) if w[-2:-1]=='0'}


def solve(mem,cap=2000000,depth_cap=None):
    """Knuth/worklist closure of first-pop facts. Height cap limits each
    individual summary (NOT the full-run depth); None means complete closure.
    Provenance children are already settled, even at equal heights.
    """
    n=mem.n;size=12*n
    # Control=q*n+i; source=2*control+b. rights Y(s,control) are completions.
    first=[[] for _ in range(size)]; waiting=[{} for _ in range(size)]
    done=[{} for _ in range(size)]; pending={}; heap=[];serial=0; settled=0
    def offer(s,end,d):
        nonlocal serial
        h,ns,*_=d
        if (depth_cap is not None and h>depth_cap) or end in done[s]:return
        key=s,end
        if key in pending and pending[key][:2]<=(h,ns):return
        pending[key]=d; heapq.heappush(heap,(h,ns,serial,s,end));serial+=1
        if len(pending)+settled>cap:raise OverflowError('summary cap')
    for i in range(n):
        for qb,op in enumerate(OPS):
            if op is None:continue
            q,b=divmod(qb,2);w,side,r=op;s=2*(q*n+i)+b
            if side=='R':offer(s,r*n+mem.add[i][w],(0,1))
            else:
                for k,a in mem.pred[i]:first[2*(r*n+k)+a].append((s,w))
    while heap:
        h,ns,_,s,end=heapq.heappop(heap);d=pending.get((s,end))
        if not d or d[:2]!=(h,ns):continue
        del pending[s,end];done[s][end]=d;settled+=1
        for outer,(h1,n1,s1) in waiting[s].items():
            offer(outer,end,(max(h1,h),n1+ns,s1,s))
        if depth_cap is not None and h+1>depth_cap:continue
        for outer,w in first[s]:
            s2=2*end+w
            if outer in waiting[s2]:continue # smallest possible first height for this (outer,s2)
            h1=h+1;n1=ns+1;waiting[s2][outer]=(h1,n1,s)
            for dest,d2 in done[s2].items():
                offer(outer,dest,(max(h1,d2[0]),n1+d2[1],s,s2))
    return done,settled


def goal(mem,done):
    st={4*mem.n+i:(0,0,()) for i in mem.init}
    for pos,b in enumerate(WORD):
        nxt={}
        for state,(h,t,path) in st.items():
            src=2*state+int(b)
            for end,(d,ns,*_) in done[src].items():
                v=max(h,d-pos),t+ns,path+((src,end),)
                if end not in nxt or v[:2]<nxt[end][:2]:nxt[end]=v
        st=nxt
    return min((v for e,v in st.items() if e//mem.n==4 and e%mem.n in mem.goal),default=None)


def expand(done,path,limit):
    todo=list(reversed(path));t=0
    while todo:
        src,end=todo.pop();yield src;t+=1
        if t>=limit:break
        d=done[src][end]
        if len(d)>2:
            s1,s2=d[2:];todo.extend(((s2,end),(s1,s2//2)))


def diagnose(mem,done,ans,limit=500000):
    """Find contradictions in the abstract run. Between two inconsistent
    visits, record concrete strings extending from the disputed cell to the
    left of the head. Retaining these suffix predicates prevents this loss.
    """
    h,t,path=ans; tape={i:int(c) for i,c in enumerate(WORD)};tape[-2]=0;tape[-1]=1
    head=0;last={};ops=[];conflicts=[];initial={-2:0,-1:1};q=4;low=0
    for i,src in enumerate(expand(done,path,limit)):
        s,b=divmod(src,2);assert s//mem.n==q
        if head not in tape:initial[head]=b
        if tape.get(head,b)!=b:conflicts.append((last.get(head,-1),i,head,tape[head]))
        w,d,q=OPS[2*q+b];ops.append((head,w));tape[head]=w;last[head]=i
        head+=1 if d=='R' else -1;low=min(head,low)
    exact=(len(ops)==t and not conflicts and q==4 and head==len(WORD) and tape[head-2]==0)
    if len(ops)==t:
        assert low==-h and q==4 and head==len(WORD)
        if tape[head-2]!=0:
            # This bit may be spurious in the final memory even without a raw read.
            p=head-2;conflicts.append((last[p],len(ops),p,tape[p]))
    if exact:return [],''.join(str(initial[-j]) for j in range(-low+1) if -j in initial and j>0)
    groups=[]
    for start,i,p,bit in conflicts:
        # Spurious discrepancies in the first two pre-specified left bits may
        # begin before the first step. The intervening suffix is then known.
        vals={-1:1,-2:0,**{j:int(c) for j,c in enumerate(WORD)}} if start<0 else {p:bit}
        group=set();hg=0
        for j in range(max(0,start),i):
            x,w=ops[j];vals[x]=w;nx=ops[j+1][0] if j+1<len(ops) else head
            if nx>p:
                s=''.join(str(vals[k]) for k in range(p+1,nx));hg=max(hg,len(s))
                group.update((str(bit)+s,str(1-bit)+s))
        if group:groups.append((hg,len(group),sorted(group)))
    return sorted(groups),None


def save(path,doc):
    if not path:return
    with open(path+'.new','w') as f:json.dump(doc,f,separators=(',',':'));f.write('\n')
    os.replace(path+'.new',path)


def refine(args):
    if args.save and os.path.exists(args.save):
        with open(args.save) as f:doc=json.load(f)
        if doc['target']!='a1-U110' or doc['window']!=args.window:raise ValueError('checkpoint mismatch')
        patterns=set(doc['patterns']);start=doc['round'];best=doc['best']
    else:
        patterns={''.join(w) for w in product('01',repeat=args.window)};start=0;best=-1
    for rd in range(start,start+args.rounds):
        mem=Memory(patterns);done,count=solve(mem,args.cap,args.limit)
        ans=goal(mem,done);horizon=None if args.limit is None else args.limit-len(WORD)+1
        # A missing summary with depth > limit can begin as far as len(WORD)-1 to the right.
        bound=(None if ans is None else ans[0]) if horizon is None else min(horizon+1,ans[0] if ans else horizon+1)
        print('round',rd,'states',mem.n,'facts',count,'left-depth >=',bound,'abstract trace',ans[:2] if ans else None,flush=True)
        out=dict(target='a1-U110',window=args.window,round=rd,best=bound,patterns=sorted(patterns))
        if bound is not None and best is not None and bound<best:raise RuntimeError('refinement lost bound')
        if args.save and (best==-1 or (bound is None or best is not None and bound>best)):
            save(args.save+'.best',out)
        save(args.save,out);best=bound
        if ans is None or (horizon is not None and ans[0]>horizon) or (args.stop is not None and bound>=args.stop):break
        groups,wit=diagnose(mem,done,ans,args.trace)
        if wit is not None:
            out['witness']='1'+wit;save(args.save,out);print('concrete witness U =',out['witness']);break
        if not groups:print('no refinable conflict in trace prefix');break
        add=set()
        for _,_,g in groups[:args.groups]:add.update(g)
        if add<=patterns:raise RuntimeError('repeated refinement')
        patterns.update(add);out['patterns']=sorted(patterns);out['round']=rd+1;save(args.save,out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--window',type=int,default=4)
    p.add_argument('--rounds',type=int,default=40);p.add_argument('--groups',type=int,default=4)
    p.add_argument('--cap',type=int,default=300000);p.add_argument('--trace',type=int,default=50000)
    p.add_argument('--limit',type=int);p.add_argument('--stop',type=int);p.add_argument('--save')
    refine(p.parse_args())

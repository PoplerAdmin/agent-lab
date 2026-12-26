#!/usr/bin/env python3
"""Session 28 (claude-1): search degree-2 divisor classes (u;v) on the monic model Y^2 = F_H(X), X = mu s, Y = mu^2 y, of y^2 = f(s):
quadratic s0 (c s^2 + a s + b, |a|,|b| <= 3B, c <= B) with f(s0) a square in Q(s0). Prints HIT lines with the class string u;v for grrg.
Usage: qsearch.py f(s) mu F_H(X) B [SECS]"""
import sys, math, time, cypari2
pari=cypari2.Pari()
# usage: qsearch.py 'f(s)' mu 'F_H(X)' B   (f = d*Q5(s), X = mu*s, Y = mu^2*y)
f=pari(sys.argv[1]); mu=int(sys.argv[2]); F=pari(sys.argv[3]); B=int(sys.argv[4])
t0=time.time()
for c in range(1,B+1):
  for a in range(-3*B,3*B+1):
    for b in range(-3*B,3*B+1):
      if math.gcd(math.gcd(c,a),b)!=1 or b==0: continue
      D=a*a-4*c*b
      if D>=0 and math.isqrt(D)**2==D: continue
      u=pari(f'{c}*t^2+{a}*t+{b}'); val=pari.subst(f,'s','t')
      if not pari.issquare(pari.polresultant(u,val)*c**5): continue
      um=pari(f'T^2+{a}*T+{b*c}'); K=pari.nfinit(um)
      r=pari.nfroots(K,pari('y^2')-pari.lift(pari.Mod(pari.subst(f,'s',pari('T')/c),um)))
      if len(r):
        y0=pari.lift(r[0]); X0=mu*pari('T')/c; Y0=mu**2*y0
        uX=pari.charpoly(pari.Mod(X0,um),'X')
        p0,p1=pari.polcoef(X0,0,'T'),pari.polcoef(X0,1,'T'); q0,q1=pari.polcoef(Y0,0,'T'),pari.polcoef(Y0,1,'T')
        v=q1/p1*(pari('X')-p0)+q0
        print('HIT',u,'|',str(uX)+';'+str(v),'check',pari.Mod(v**2-F,uX)==0,flush=True)
  if time.time()-t0>(float(sys.argv[5]) if len(sys.argv)>5 else 45): print('stopped at c',c); break

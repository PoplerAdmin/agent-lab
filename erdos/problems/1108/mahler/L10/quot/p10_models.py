import sys, cypari2
pari=cypari2.Pari()
specs=[("100111111001","x^10 - x^9 + x^8 + x^6 + x^4 + x^2 - x + 1",2),("101001100101","x^10 - x^9 + 2*x^8 - 2*x^7 + 2*x^6 - x^5 + 2*x^4 - 2*x^3 + 2*x^2 - x + 1",17),
("101100001101","x^10 - x^9 + 2*x^8 - x^7 + x^6 - x^5 + x^4 - x^3 + 2*x^2 - x + 1",13),("110010010011","x^10 + x^6 - x^5 + x^4 + 1",5),
("111001100111","x^10 + x^8 - x^7 + x^6 + x^4 - x^3 + x^2 + 1",2),("111011110111","x^10 + x^8 - x^7 + 2*x^6 - x^5 + 2*x^4 - x^3 + x^2 + 1",11)]
w=pari('w')
def P5of(g):
    c=[int(pari.polcoef(g,i)) for i in range(11)]
    # x^j + x^-j as polynomial in w
    T=[pari(2),w]
    for j in range(2,6): T.append(w*T[-1]-T[-2])
    P=c[5]+sum(c[5+j]*T[j] for j in range(1,6))
    assert pari.simplify(pari.subst(P,'w',pari('x+1/x'))*pari('x^5')-g)==0
    return P
for pat,gs,d in specs:
    g=pari(gs); P=P5of(g)
    for sg in (1,-1):   # quotient w + 2 (sg=1) uses w = -2 + 1/s ; quotient w - 2 (sg=-1) uses w = 2 + 1/s
        w0=-2*sg
        Q5=pari.simplify(pari.subst(P,'w',w0+pari('1/s'))*pari('s^5'))
        mu=d*int(pari.pollead(Q5))
        FH=pari.simplify(pari.subst(d*Q5,'s',pari('X')/mu)*mu**4)
        assert pari.pollead(FH)==1
        print(pat,d,'w%+d'%(2*sg),'mu',mu,str(FH).replace(' ',''),pari.polisirreducible(FH))

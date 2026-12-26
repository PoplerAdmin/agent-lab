"""Universal Bellman certificate for completion.distance, exact affine arithmetic.

Each call represents all i,j >= 0 at once, not just sample evaluations.
Arithmetic outside the supported partition fails closed.
"""
from dataclasses import dataclass

from completion import boundary, distance


@dataclass(frozen=True, eq=False)
class Form:
    c: int
    i: int = 0
    j: int = 0

    def __add__(self, other):
        b = form(other)
        return Form(self.c+b.c, self.i+b.i, self.j+b.j)

    __radd__ = __add__

    def __sub__(self, other):
        return self + (-1)*form(other)

    def __rmul__(self, k):
        assert type(k) is int
        return Form(k*self.c, k*self.i, k*self.j)

    def __divmod__(self, d):
        assert type(d) is int and d > 0 and self.i%d == self.j%d == 0
        return Form(self.c//d,self.i//d,self.j//d), self.c%d

    def __mod__(self, d):
        return divmod(self,d)[1]

    def nonnegative(self):
        return min(self.c,self.i,self.j) >= 0

    def __bool__(self):
        # All words in this parameter cell take the same branch.
        assert self.nonnegative()
        if self.c == 0:
            assert self.i == self.j == 0, 'mixed zero test'
        return self.c != 0

    def __eq__(self, other):
        assert type(other) is int and other == 0, 'unexpected equality test'
        return not bool(self)


def form(x):
    if isinstance(x,Form):
        return x
    assert type(x) is int
    return Form(x)


def check():
    n=0
    for q in 'CEDF':
        for r in range(16):
            for z in [Form(0),Form(1),*(Form(2+k,0,8) for k in range(8))]:
                s=q,Form(4+r,16,0),z
                d=form(distance(*s))
                assert d.c>0 and d.nonnegative()
                slack=[form(distance(*boundary(s,x)))+1-d for x in (0,1)]
                assert all(a.nonnegative() for a in slack)
                assert any((a.c,a.i,a.j)==(0,0,0) for a in slack)
                n+=1
    assert distance('A',4,0)==0
    print(f'{n} affine parameter cells: all edges lower-bounded, tight edge in every cell')


if __name__=='__main__':
    check()

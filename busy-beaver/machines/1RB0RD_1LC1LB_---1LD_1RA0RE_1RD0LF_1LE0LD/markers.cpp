// Trace the lifetime of each 0001 in the section's right suffix S.
#include "orbit.hpp"
struct Mark { U born,a,context; I pos,lo,bx; };
int main(int argc,char**argv) try {
    if (argc!=2) throw std::runtime_error("usage: markers TURNS_FROM_BLANK");
    U limit=std::stoull(argv[1]); Orbit s; std::vector<Mark> active;
    U births=0, maxlive=0;
    while (s.i<limit && !s.halted) {
        I ox=s.x; U joins=s.joins;
        s.step();
        for (auto &m:active) m.lo=std::min(m.lo,s.low);
        while (!active.empty() && active.back().pos<s.keep) {
            Mark m=active.back(); active.pop_back();
            std::cout<<"death "<<m.born<<' '<<m.pos<<' '<<m.a<<' '<<m.context<<' '
                     <<s.i-m.born<<' '<<m.bx-m.lo<<' '<<s.keep-m.pos<<' '<<s.halted<<'\n';
        }
        if (joins!=s.joins) {
            I pos=ox+2;
            if (s.S.prefix(4,U(pos-(s.x+3)))==8) {
                if (s.left_pairs<1 || (!active.empty() && pos>=active.back().pos))
                    throw std::logic_error("birth invariant failed");
                active.push_back({s.i,s.left_pairs,s.L.prefix(32),pos,s.x,s.x});
                ++births; maxlive=std::max<U>(maxlive,active.size());
            }
        }
    }
    std::cout<<"births="<<births<<" active="<<active.size()<<" max_live="<<maxlive<<'\n';
    s.report(); return 0;
} catch(const std::exception &e) { std::cerr<<e.what()<<'\n'; return 1; }

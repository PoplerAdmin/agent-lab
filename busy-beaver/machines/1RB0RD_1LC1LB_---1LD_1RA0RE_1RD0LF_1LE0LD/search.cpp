#include "orbit.hpp"

int main(int argc, char **argv) try {
    if(argc!=3 && argc!=4) throw std::runtime_error("usage: search MAX_RETURNS CHECKPOINT [--resume]");
    U goal=std::stoull(argv[1]); string file=argv[2]; Orbit s;
    if(argc==4) { if(string(argv[3])!="--resume") throw std::runtime_error("expected --resume"); s.load(file); }
    else if(std::ifstream(file)) throw std::runtime_error("checkpoint exists: use --resume or new path");
    auto last=std::chrono::steady_clock::now();
    while(s.i<goal && s.t<CEILING && !s.halted) {
        s.step();
        bool first=s.first && s.first==s.i;
        if (first || ((s.i&65535)==0 && std::chrono::steady_clock::now()-last>=std::chrono::seconds(30))) {
            s.save(file); s.report(); last=std::chrono::steady_clock::now();
            if (first) s.save(file+".first-join");
        }
    }
    s.save(file); s.report(); return 0;
} catch (const std::exception &e) { std::cerr << e.what() << '\n'; return 1; }

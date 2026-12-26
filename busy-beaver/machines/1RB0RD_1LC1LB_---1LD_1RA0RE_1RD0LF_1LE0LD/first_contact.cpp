// First contact with a given 0001 in S; right of it is never read. Each trial
// assigns a finite near-first left context and makes no assumption beyond it.
#include <array>
#include <cstdint>
#include <iostream>
#include <random>
#include <string>
#include <stdexcept>
using std::string;
constexpr char table[]="1RB0RD1LC1LB---1LD1RA0RE1RD0LF1LE0LD";
struct Rule { int q,d,b; };
Rule rules[6][2];
struct Result { int which,used,t; };
Result run(const string& left,int a,int budget) {
    constexpr int MAX=512;
    std::array<unsigned char,MAX> tape{};
    int h=int(left.size())-1, lo=h;
    for(size_t i=0;i<left.size();++i) tape[h-i]=left[i]-'0';
    string g="101"; for(int i=0;i<a;++i) g+="10"; g+="1";
    const int p=h+1+int(g.size());
    if (h<0 || p>=MAX) throw std::invalid_argument("context too large or empty");
    for(size_t i=0;i<g.size();++i) tape[h+1+i]=g[i]-'0';
    int q=4;
    for(int t=0;t<=budget;++t) {
        int used=int(left.size())-lo;
        if(h==p) return {2*q+tape[p-2],used,t};
        if(h<0) return {12,used,t}; // reached unassigned left cell
        if(t==budget) return {13,used,t};
        lo=std::min(lo,h);
        Rule r=rules[q][tape[h]];
        if(r.q<0) return {14,int(left.size())-lo,t}; // unrelated C0
        tape[h]=r.b; q=r.q; h+=r.d;
    }
    throw std::logic_error("unreachable");
}
int main(int argc,char**argv) try {
    if (argc!=6) throw std::invalid_argument("usage: first_contact a prefix_or_dash width trials seed");
    for(int q=0;q<6;++q) for(int b=0;b<2;++b) {
        const char *s=table+3*(2*q+b);
        rules[q][b]={s[2]=='-'?-1:s[2]-'A',s[1]=='R'?1:-1,s[0]-'0'};
    }
    int a=std::stoi(argv[1]), width=std::stoi(argv[3]); string prefix=argv[2];
    if (prefix=="-") prefix="";
    if(a<0 || a>128 || width<1 || width>500 || width+4+2*a>=512 || int(prefix.size())>width || prefix.find_first_not_of("01")!=string::npos)
        throw std::invalid_argument("invalid context");
    uint64_t trials=std::stoull(argv[4]); std::mt19937_64 rng(std::stoull(argv[5]));
    std::array<uint64_t,15> counts{}; string best;
    for (uint64_t i=0;i<trials;++i) {
        string left=prefix; int flip=(i%4==0?4:i%4==1?2:i%4==2?1:0);
        uint64_t bits=0; int remaining=0,last=0;
        for(int k=left.size();k<width;++k) {
            int consume=flip+1;
            if(remaining<consume) {bits=rng(); remaining=64;}
            last^=(bits&((1<<consume)-1))!=0; bits>>=consume; remaining-=consume;
            left+=char('0'+last);
        }
        Result r=run(left,a,100000); ++counts[r.which];
        if(r.which==8 && (best.empty() || r.used<int(best.size()))) {
            best=left.substr(0,r.used);
            std::cout<<"witness trial="<<i<<" bits="<<r.used<<" steps_to_contact="<<r.t<<" left="<<best<<std::endl;
        }
    }
    for(int i=0;i<12;++i) if(counts[i]) std::cout<<char('A'+i/2)<<i%2<<'='<<counts[i]<<' ';
    std::cout<<"unknown_left="<<counts[12]<<" time_cap="<<counts[13]<<" unrelated_halt="<<counts[14]<<'\n';
} catch(const std::exception& e) { std::cerr<<e.what()<<'\n'; return 1; }

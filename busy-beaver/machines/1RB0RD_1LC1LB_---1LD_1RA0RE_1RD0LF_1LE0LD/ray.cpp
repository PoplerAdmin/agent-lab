// Seed 180739, all birth parameters a>=1 at once.  See RAY.md.
// DFS reveals the next free bit only when first read. A stopped/ambiguous cap
// is counted separately and is NOT a safety proof. One core, resumable shards.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>
using U=uint64_t; using std::string;
constexpr int ORIGIN=64, NC=320, LIM=NC-ORIGIN-1, WIN=8;
constexpr char M[]="1RB0RD1LC1LB---1LD1RA0RE1RD0LF1LE0LD";
struct Rule{int w,dx,q;};Rule op[12];
struct Tape{
    std::array<U,NC/64> b{};
    int get(int p)const{int a=p+ORIGIN;return int(b[a/64]>>(a%64)&1);}
    void set(int p,int v){int a=p+ORIGIN;U m=U(1)<<(a%64);if(v)b[a/64]|=m;else b[a/64]&=~m;}
};
struct State{Tape t;int q=4,h=0,hi=0,minread=0;};
int raybit(int h){return h<=3?(h&1):!(h&1);}
enum Kind{LEFT,HIT,ESCAPE,HALT,CYCLE,CAP};
const char* label[]={"left","hit","escape","halt","cycle","cap"};
struct End{Kind k;int a;};
// hi is greatest previously read/entered coordinate. A new virgin cell on the
// ray has a known bit; deeper cells have never been read. Relative coordinates.
End drive(State &s,int lo,int budget){
    // Detect translated loops at successive fresh right records. Only compare
    // within this call. No left crossing in the repeated interval may inspect
    // a cell outside the WIN-bit witness. A missed cycle only delays pruning.
    struct Mark{int h,q,key,low;};std::array<Mark,32> hist{};int used=0;
    for(int time=0;time<budget;++time){
        int h=s.h;
        if(h<lo)return {LEFT,0};
        if(h>LIM)return {CAP,0};
        if(h>s.hi){
            if(h!=s.hi+1)throw std::logic_error("head skipped cell");
            s.hi=h;s.t.set(h,raybit(h));
            if(h>=4){
                if(s.q==4 && !raybit(h)){
                    if(h>=7 && !s.t.get(h-2))return {HIT,(h-5)/2};
                    return {ESCAPE,0}; // E0 then D on virgin 1; prior zero now 1
                }
                if(s.q==3){
                    if(raybit(h) && h+1>=7 && !s.t.get(h-1))return {HIT,(h-4)/2};
                    return {ESCAPE,0};
                }
                if(h>=7 && h-WIN>=lo){
                    int key=0;for(int j=1;j<=WIN;++j)key=2*key+s.t.get(h-j);
                    for(int j=0;j<used;++j){const auto &m=hist[j];
                        if(m.q==s.q && key==m.key && !((h-m.h)&1) && m.low>=m.h-WIN)return {CYCLE,0};
                    }
                    if(used==32){std::move(hist.begin()+1,hist.end(),hist.begin());--used;}
                    hist[used++]={h,s.q,key,h};
                }
            }
        }
        for(int j=0;j<used;++j)hist[j].low=std::min(hist[j].low,h);
        s.minread=std::min(s.minread,h);int b=s.t.get(h);auto r=op[2*s.q+b];if(r.q<0)return {HALT,0};
        s.t.set(h,r.w);s.q=r.q;s.h+=r.dx;
    }
    return {CAP,0};
}
struct Stats{
    std::array<U,6> cnt{}; // full-width assignments (NOT distinct outcomes)
    std::map<int,std::pair<int,string>> best; // minimum read left extent, witness prefix
    void add(End e,int d,int D,int read,const string& u){
        cnt[e.k]+=U(1)<<(D-d);
        if(e.k==HIT){auto it=best.find(e.a);
            if(it==best.end() || read<it->second.first){best[e.a]={read,u.substr(0,read+1)};}}
    }
};
void dfs(State s,int d,int D,int budget,string& u,Stats& st){
    auto e=drive(s,-d,budget);
    if(e.k!=LEFT || d==D){st.add(e,d,D,-s.minread,u);return;}
    u.push_back('0');s.t.set(-d-1,0);dfs(s,d+1,D,budget,u,st);
    u.back()='1';s.t.set(-d-1,1);dfs(s,d+1,D,budget,u,st);u.pop_back();
}
struct Config{string pref,path;int D,split,budget;};
void checkpoint(const Config& c,U next,const Stats& st){
    if(c.path=="-")return;
    std::ofstream f(c.path+".new");f<<"ray1 "<<c.pref<<' '<<c.D<<' '<<c.split<<' '<<c.budget<<' '<<next<<'\n';
    for(auto n:st.cnt)f<<n<<' ';
    f<<'\n';for(auto [a,v]:st.best)f<<a<<' '<<v.first<<' '<<v.second<<'\n';f.close();
    if(!f || std::rename((c.path+".new").c_str(),c.path.c_str()))throw std::runtime_error("checkpoint write failed");
}
void report(U next,U total,const Stats& st){
    std::cout<<"shards="<<next<<'/'<<total;
    for(int i=0;i<6;++i)std::cout<<' '<<label[i]<<'='<<st.cnt[i];
    for(auto [a,v]:st.best)std::cout<<" a"<<a<<"=("<<v.first<<','<<v.second<<')';
    std::cout<<std::endl;
}
int main(int argc,char**argv)try{
    if(argc!=6)throw std::invalid_argument("ray PREFIX DEPTH SHARD_BITS STEP_CAP CHECKPOINT_or_dash");
    Config c{argv[1],argv[5],std::stoi(argv[2]),std::stoi(argv[3]),std::stoi(argv[4])};
    int free=c.D+1-int(c.pref.size());
    if(c.pref.empty()||c.pref.find_first_not_of("01")!=string::npos||c.D>60||free<0||c.split<0||c.split>std::min(30,free)||c.budget<1)throw std::invalid_argument("invalid search bounds");
    for(int i=0;i<12;++i)op[i]={M[3*i]-'0',M[3*i+1]=='R'?1:-1,M[3*i+2]=='-'?-1:M[3*i+2]-'A'};
    Stats st;U next=0,total=U(1)<<c.split;
    if(c.path!="-"){
        std::ifstream f(c.path);if(f){string ver,p;int D,S,B;
            if(!(f>>ver>>p>>D>>S>>B>>next)||ver!="ray1"||p!=c.pref||D!=c.D||S!=c.split||B!=c.budget||next>total)throw std::runtime_error("checkpoint mismatch");
            U sum=0;for(auto &n:st.cnt){if(!(f>>n))throw std::runtime_error("missing counters");sum+=n;}
            if(sum!=next*(U(1)<<(free-c.split)))throw std::runtime_error("checkpoint subtotal");
            int a,d;string u;while(f>>a>>d>>u)st.best[a]={d,u};if(!f.eof())throw std::runtime_error("bad checkpoint trailer");
        }
    }
    for(;next<total;++next){
        string u=c.pref;for(int j=0;j<c.split;++j)u+=char('0'+((next>>j)&1));
        State s;for(size_t i=0;i<u.size();++i)s.t.set(-int(i),u[i]-'0');
        dfs(s,int(u.size())-1,c.D,c.budget,u,st);
        checkpoint(c,next+1,st);
        if(next+1==total || (next&(next+1))==0 || (next+1)%128==0)report(next+1,total,st);
    }
    if(next==total){U sum=0;for(auto x:st.cnt)sum+=x;if(sum!=(U(1)<<free))throw std::runtime_error("coverage failed");report(next,total,st);}
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

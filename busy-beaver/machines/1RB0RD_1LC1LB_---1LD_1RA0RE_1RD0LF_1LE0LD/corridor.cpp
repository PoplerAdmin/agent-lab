// Right-half control relaxation for seed 180739. See CORRIDOR.md.
// At each left exit an oracle chooses the next entering state in ABDE.
// Only the uniform periodic virgin tail is used. All h are relative to the cut.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using U=uint64_t;
constexpr char machine[]="1RB0RD1LC1LB---1LD1RA0RE1RD0LF1LE0LD";
constexpr int B=6, mask=(1<<B)-1;
struct Op { int w,d,q; }; Op op[6][2];
struct Skip { int word,exit,q; }; Skip tab[2][64][6];
void init() {
    for(int q=0;q<6;++q)for(int b=0;b<2;++b){auto s=machine+6*q+3*b;
        op[q][b]={s[0]-'0',s[1]=='L'?-1:1,s[2]=='-'?-1:s[2]-'A'};}
    for(int side=0;side<2;++side)for(int t=0;t<=mask;++t)for(int q=0;q<6;++q){
        int w=t,r=q,h=side?B-1:0;bool seen[B][64][6]={};
        while(0<=h&&h<B){
            if(seen[h][w][r]){r=-1;break;}seen[h][w][r]=true;
            int b=(w>>h)&1;auto o=op[r][b];r=o.q;if(r<0)break;
            w^=(o.w^b)<<h;h+=o.d;
        }
        tab[side][t][q]={w,h,r};
    }
}
// word = written bits (near cell low) with one sentinel above the highest
// previously entered cell. Thus different virgin frontiers stay distinct.
// Event masks refer to distances from the cut to a fresh odd (absolute) zero.
struct Events { std::array<U,3> hit{}; U live=0; };
U visit(U t,int q,int phase,Events& e) {
    int n=63-__builtin_clzll(t),h=0;
    U slow=0,power=1,age=0;int sh=-1,sq=-1;
    for(;;){
        if(h<0)return t;
        if(h==n){
            if(n>=62)throw std::runtime_error("tape limit: layer NOT completed");
            int b=(phase+h)%2;
            if(!b){
                if(h>=4 && q==0 && ((t>>(h-4))&15)==12)e.hit[0]|=U(1)<<h;
                if(h>=3 && q==3 && ((t>>(h-3))&7)==4)e.hit[1]|=U(1)<<h;
                if(h>=2 && q==4 && !((t>>(h-2))&1))e.hit[2]|=U(1)<<h;
                // On the alternating virgin suffix D and E glide immediately.
                // A with 10101 behind repeats at the next odd record (28 steps).
                if(q==3 || q==4 || (q==0 && h>=5 && ((t>>(h-5))&31)==21))return 0;
                e.live|=U(1)<<h;
            }
            t^=U(1-b)<<n; ++n;t|=U(1)<<n;
        }
        if(t==slow && h==sh && q==sq)return 0;
        if(age==0){slow=t;sh=h;sq=q;}
        if(++age==power){if(power>=U(1)<<27)throw std::runtime_error("step cap: layer NOT completed");power*=2;age=0;}
        int left=h-h%B;
        if(left+B<=n && (h==left || h==left+B-1)){
            int w=(t>>left)&mask;auto a=tab[h!=left][w][q];
            if(a.q<0)return 0;
            t^=U(w^a.word)<<left;h=left+a.exit;q=a.q;
        }else{
            int b=(t>>h)&1;auto o=op[q][b];if(o.q<0)return 0;
            t^=U(o.w^b)<<h;h+=o.d;q=o.q;
        }
    }
}
// Pages favor localized growth near the cut. Abort rather than drop a state.
struct Seen {
    std::unordered_map<U,std::array<U,64>> pages;
    bool insert(U x) {
        auto& page=pages[x>>12];auto& bits=page[(x>>6)&63];U b=U(1)<<(x&63);
        if(bits&b)return false;
        bits|=b;return true;
    }
};
void emit(std::ostream& out,int d,size_t front,U total,const Events& e){
    out<<d<<'\t'<<front<<'\t'<<total;
    for(U a:e.hit)out<<'\t'<<a;
    out<<'\t'<<e.live<<std::endl;
}
int main(int argc,char**argv)try{
    if(argc!=5)throw std::invalid_argument("corridor PHASE MAX_CALLS MAX_FRONT OUTPUT_OR_DASH");
    int phase=std::stoi(argv[1]),maxd=std::stoi(argv[2]);U maxfront=std::stoull(argv[3]);
    if((phase!=0 && phase!=1)||maxd<1||!maxfront)throw std::invalid_argument("invalid bounds");
    const std::string path=argv[4];std::vector<std::string> prefix;
    if(path!="-"){
        std::ifstream old(path);std::string s;
        while(std::getline(old,s))prefix.push_back(s);
    }
    std::string header="# corridor-v1 phase="+std::to_string(phase)+" cols=calls front seen hit01 hit001 hit0001 live (cumulative bit masks)";
    if(!prefix.empty() && prefix[0]!=header)throw std::runtime_error("wrong phase / checkpoint");
    std::ofstream file;if(path!="-"){file.open(path,std::ios::app);if(!file)throw std::runtime_error("output open");if(prefix.empty())file<<header<<std::endl;}
    init();std::cout<<header<<std::endl;
    Seen seen;seen.insert(1);std::vector<U> front{1},next;Events events;U total=1;
    for(int d=1;d<=maxd;++d){
        next.clear();
        for(U t:front)for(int q:{0,1,3,4}){
            U u=visit(t,q,phase,events);
            if(u&&seen.insert(u)){
                next.push_back(u);
                if(next.size()>maxfront || seen.pages.size()>1300000)throw std::runtime_error("memory cap: layer NOT completed");
            }
        }
        total+=next.size();emit(std::cout,d,next.size(),total,events);
        if(path!="-"){
            if(size_t(d)<prefix.size()){
                std::string line=std::to_string(d)+"\t"+std::to_string(next.size())+"\t"+std::to_string(total);
                for(U a:events.hit)line+='\t'+std::to_string(a);
                if(prefix[d]!=line+'\t'+std::to_string(events.live))throw std::runtime_error("checkpoint replay mismatch");
            }else{emit(file,d,next.size(),total,events);if(!file)throw std::runtime_error("output write");}
        }
        front.swap(next);if(front.empty())break;
    }
    return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}

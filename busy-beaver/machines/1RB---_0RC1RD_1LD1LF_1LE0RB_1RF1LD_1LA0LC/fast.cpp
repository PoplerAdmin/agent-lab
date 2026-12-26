// Fast path for the paired-frontier map (seed 2968), only e=0 and no
// zero-stack underflow. On a general-branch input, return FALLBACK, never
// HALT. See NORMAL.md. Logical bit 0 is the LEFTMOST input bit.
#include <array>
#include <bit>
#include <cstdint>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using U = uint64_t;
constexpr int B=8, CAP=2*B;
struct Entry { uint16_t zeros; int16_t cost; int8_t delta; uint8_t end; };
static Entry table[2*(1<<B)][2][CAP+1];

// Left-to-right scan of a block: a debt requests a zero from the right.
static Entry compile(int len, int v, int parity, int initial) {
    int debt=initial, zeros=0, cost=0;
    auto push = [&](int j) {
        if (debt) { --debt; cost+=4*j; }
        else zeros|=1<<j;
    };
    for (int j=0; j<len; ++j) {
        int x=(v>>j)&1;
        cost += x ? 2 : 6; // outward B sweep
        if (parity) { // reverse a pop: s'=1
            ++debt; cost+=6-4*(j+1);
        } else if (x) { // reverse push2; newest zero first
            push(j); push(j+1); cost+=4;
        } else { push(j); cost+=2; }
        parity ^= x;
    }
    return {uint16_t(zeros), int16_t(cost), int8_t(debt-initial), uint8_t(parity)};
}
static void init() {
    for (int len=1; len<=B; ++len) for (int v=0; v<1<<len; ++v)
        for (int p=0;p<2;++p) for (int d=0;d<=CAP;++d)
            table[(1<<len)|v][p][d]=compile(len,v,p,d);
}
struct Bits {
    vector<uint8_t> bytes;
    int n=0, parity=0;
    void parse(const string &s) {
        if (s.size()>100000000) throw runtime_error("input too long");
        n=s.size(); parity=0; bytes.assign((n+7)/8,0);
        for (int i=0;i<n;++i) {
            if (s[i]=='1') { bytes[i/8]|=1<<(i%8); parity^=1; }
            else if (s[i]!='0') throw runtime_error("not binary");
        }
    }
    string str() const {
        string s(n,'0');
        for (int i=0;i<n;++i) s[i]+=(bytes[i/8]>>(i%8))&1;
        return s;
    }
};
// Returns the debt at the right end. >2: discard partial output and use sweep.py.
static int step(const Bits &a, Bits &o, U &steps, int &head) {
    if (a.n>100000000) throw runtime_error("frontier limit");
    const int n=a.n, pad=a.parity;
    o.n=n+2+pad; o.bytes.resize((o.n+7)/8);
    int debt=0,p=pad,prevZero=0,outCarry=0; unsigned outXor=0;
    steps=12+4*pad; head=-2-2*pad;
    for (int i=0;i<n;i+=B) {
        int len=min(B,n-i);
        auto &e=table[(1<<len)|a.bytes[i/B]][p][min(debt,CAP)];
        debt+=e.delta; p=e.end;
        steps+=int64_t(e.cost)+4LL*len*debt;
        int mask=(1<<len)-1;
        int bits=(~(prevZero|e.zeros))&mask;
        prevZero=e.zeros>>len;
        int y=(bits<<pad)|outCarry;
        o.bytes[i/B]=y&mask; outXor^=y&mask; outCarry=y>>len;
    }
    if (debt>2) return debt;
    if (p || prevZero) throw logic_error("inconsistent terminal state");
    steps+=(debt==2 ? 4 : 0);
    // Two rightmost bits from the initial 00 stack, nearest first.
    int end=(((1<<debt)-1)<<pad)|outCarry;
    int pos=n%8;
    if (!pos) o.bytes[n/8]=0;
    o.bytes[n/8]|=(end<<pos)&255;
    if ((n/8+1)<int(o.bytes.size())) o.bytes[n/8+1]=(end<<pos)>>8;
    outXor^=end; o.parity=popcount(outXor)&1;
    return debt;
}

struct State { U returns=4, steps=457; int64_t head=-15; Bits data; };
static void save(const string &path, const State &s) {
    const string temp=path+".new";
    ofstream f(temp); f.exceptions(ios::badbit|ios::failbit);
    f<<s.returns<<' '<<s.steps<<' '<<s.head<<' '<<s.data.str()<<'\n'; f.close();
    filesystem::rename(temp,path);
    cout<<"returns="<<s.returns<<" steps="<<s.steps<<" head="<<s.head<<" bits="<<s.data.n<<endl;
}
int main(int argc,char **argv) try {
    init();
    if (argc==2 && string(argv[1])=="step") {
        string w; Bits a,o; U t; int h;
        while(cin>>w) {
            a.parse(w=="-" ? "" : w); int d=step(a,o,t,h);
            if (d>2) cout<<"FALLBACK "<<d<<'\n';
            else cout<<t<<' '<<h<<' '<<o.str()<<' '<<d<<'\n';
        }
        return 0;
    }
    if (argc!=5 || string(argv[1])!="orbit") throw runtime_error("step | orbit TARGET CHECKPOINT INTERVAL");
    U target=stoull(argv[2]),interval=stoull(argv[4]); string path=argv[3];
    if (!interval) throw runtime_error("zero checkpoint interval");
    State s; string data="0101010101010"; // checked at fourth return in test_fast.py
    if (filesystem::exists(path)) {
        ifstream f(path); string junk;
        if (!(f>>s.returns>>s.steps>>s.head>>data) || (f>>junk)) throw runtime_error("invalid checkpoint");
    }
    s.data.parse(data); Bits o;
    while(s.returns<target) {
        U t; int h; int d=step(s.data,o,t,h);
        if (d>2) { save(path,s); cout<<"FALLBACK: pre-return state saved, debt="<<d<<endl; return 2; }
        if (UINT64_MAX-s.steps<t) throw overflow_error("step counter limit");
        ++s.returns; s.steps+=t; s.head+=h; swap(s.data,o);
        if (!(s.returns%interval) || s.returns==target) save(path,s);
    }
    return 0;
} catch(const exception &e) { cerr<<e.what()<<'\n'; return 1; }

// Literal oracle for check_delay.py. Input lines: number-of-returns data-word.
// Output: raw step count, observed -2/-4 trace, whole last section BEFORE
// the test sweep, outcome, head displacement on test sweep. No sweep rules.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
static const string tm[] = {"1RB---","0RC1RD","1LD1LF","1LE0RB","1RF1LD","1LA0LC"};
static void run(int wanted, const string &word) {
    if (wanted<0 || wanted>100 || word.size()>500000) throw runtime_error("input limit");
    int h=8*(wanted+3), q=0, base=h, low=h;
    vector<char> tape(h+2*word.size()+32);
    tape[h+1]=tape[h+2]=1;
    for (size_t i=0;i<word.size();++i) {
        if (word[i]!='0' && word[i]!='1') throw runtime_error("not binary");
        tape[h+3+2*i]=word[i]-'0'; tape[h+4+2*i]=1;
    }
    string trace, terminal=word;
    int turns=0;
    for (uint64_t t=0;t<1000000000;++t) {
        const int b=tape.at(h);
        if (tm[q][3*b]=='-') {
            if (turns!=wanted) throw runtime_error("premature undefined");
            cout<<t<<' '<<(trace.empty()?"-":trace)<<' '<<terminal<<" H "<<h-base<<'\n';
            return;
        }
        if (q==0 && h<low) {
            if (turns==wanted) {
                cout<<t<<' '<<(trace.empty()?"-":trace)<<' '<<terminal<<" R "<<h-base<<'\n';
                return;
            }
            int delta=h-base;
            if (delta!=-2 && delta!=-4) throw runtime_error("unexpected displacement");
            trace += (delta==-2?'0':'1');
            base=h;
            if (++turns==wanted) {
                int right=int(tape.size())-1;
                while (right>=h && !tape[right]) --right;
                if ((right-h)%2 || !tape.at(h+1) || !tape.at(h+2) || tape[h])
                    throw runtime_error("not a standard e=0 section");
                terminal.clear();
                for (int j=h+3;j<right;j+=2) {
                    if (!tape[j+1]) throw runtime_error("non-unit separator");
                    terminal+=char('0'+tape[j]);
                }
            }
        }
        low=min(low,h);
        tape[h]=tm[q][3*b]-'0';
        h+=(tm[q][3*b+1]=='R'?1:-1);
        q=tm[q][3*b+2]-'A';
        if (h<0) throw runtime_error("left tape guard");
        if (size_t(h)>=tape.size()) tape.resize(tape.size()*2);
    }
    throw runtime_error("raw step limit");
}
int main() try {
    int t; string w;
    while (cin>>t>>w) run(t,w);
    return 0;
} catch (const exception &e) { cerr<<e.what()<<'\n'; return 1; }

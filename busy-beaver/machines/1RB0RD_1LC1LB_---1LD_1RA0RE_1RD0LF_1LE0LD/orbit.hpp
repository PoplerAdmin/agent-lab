#pragma once
// Exact batched E->D->E replay for seed 180739, with an alternating-run tape.
// Standalone C++17; checkpoint order is farthest run first, top of stack last.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>
using U = uint64_t;
using I = int64_t;
using std::string;
constexpr U CEILING = U(1) << 60;  // safety margin for all additions, lengths and positions

struct Run { int bit; U len; };
struct Stack {
    std::vector<Run> v;
    int top() const { return v.empty() ? 0 : v.back().bit; }
    U len() const { return v.empty() ? 0 : v.back().len; }
    void drop(U n) {
        Run &r = v.back();
        r.len -= n;
        r.bit ^= n & 1;
        if (!r.len) v.pop_back();
    }
    int pop() {
        int b = top();
        if (!v.empty()) drop(1);
        return b;
    }
    // Push an alternating word of length n and first bit b (in near-first order).
    // Discard its last bit if it would be a trailing far-end zero on a blank stack.
    void put(int b, U n=1) {
        if (!n) return;
        int last = b ^ ((n-1)&1);
        if (v.empty() && !last) --n;
        if (!n) return;
        if (!v.empty() && last != top()) {
            v.back().bit = b;
            v.back().len += n;
        } else v.push_back({b,n});
    }
    U prefix(unsigned k, U skip=0) const {
        U out=0; unsigned used=0;
        for (auto it=v.rbegin(); it!=v.rend() && k; ++it) {
            if (skip>=it->len) { skip-=it->len; continue; }
            unsigned n=unsigned(std::min<U>(k,it->len-skip));
            U bits=(it->bit^(skip&1)) ? 0x5555555555555555ULL : 0xaaaaaaaaaaaaaaaaULL;
            // Build with nearest bit at low end; caller uses at most 32 bits.
            out |= (bits & ((U(1)<<n)-1)) << used;
            used+=n;
            k-=n; skip=0;
        }
        return out;
    }
    bool zero_pair_nonblank() const {
        return !v.empty() && top()==0 && len()==1;
        // The last bit of the farthest run is 1; hence another 0 follows this 0.
    }
    U ones() const {
        U s=0;
        for (Run r:v) s+=(r.len+r.bit)/2;
        return s;
    }
};
struct Orbit {
    U i=0, t=14, joins=0, exposed=0, first=0;
    I x=2;
    bool halted=false;
    Stack L,S;
    // Ephemeral facts about the last step, not needed to resume the orbit.
    I keep=0, low=0; // first preserved physical right-suffix cell; leftmost head visited
    U left_pairs=0;
    Orbit() { L.put(1); L.put(0); L.put(0); L.put(1); S.put(1); }
    void tick(U n, bool right) { t+=n; x += right ? I(n) : -I(n); }
    void step() {
        if(t>=CEILING || halted) throw std::runtime_error("time ceiling or halted");
        // L includes E's current cell; S omits the compulsory 10 on its right.
        // Use the physical return phases rather than the integer map's closed forms.
        ++i;
        bool possible_join = S.zero_pair_nonblank();
        exposed += possible_join;
        S.put(1,2);
        low=x;
        U a=0;
        while (L.top()==1) {
            U n=L.len() & ~U(1);
            if (n) { L.drop(n); a+=n/2; tick(n,false); }
            else {
                L.pop();
                int b=L.pop();
                tick(2,false);
                if (b) { // E11 -> D at the next unread cell, with 00 on its right
                    S.put(1,2*a); S.put(0); S.put(0);
                    int c=L.pop(); S.put(c);
                    if (!c && possible_join) { ++joins; if (!first) first=i; }
                    goto sweep;
                }
                ++a; // last 1 followed by a virgin blank
            }
        }
        low=x; L.pop(); L.put(1); tick(1,true); S.put(1,2*a);
        sweep:
        low=std::min(low,x);
        left_pairs=a;
        // D scans S, L no longer includes the head. Consume pairs until the first equal pair.
        for (;;) {
            U n=S.len() & ~U(1);
            if (n) { int b=S.top(); S.drop(n); L.put(b,n); tick(n,true); continue; }
            int b=S.pop(), c=S.pop();
            if (b!=c) { L.put(b,2); tick(2,true); continue; }
            keep=x+(b?2:3);
            if (b) { // D11 -> 10, E one to left; suppress the compulsory 10
                t+=3; --x; low=std::min(low,x); return;
            }
            int d=S.pop();
            if (!d) { S.put(1); t+=7; --x; low=std::min(low,x); return; } // D000 -> E |101
            // D001 -> B moving left across the three new ones and any preceding ones.
            U j=0;
            while (L.pop()) ++j;
            if (!L.top()) {
                for (U k=0;k<j+4;++k) S.put(1);
                t+=j+6; x-=I(j+2); low=std::min(low,x); halted=true; return;
            }
            L.pop();
            int e=L.pop();
            if (!e) L.put(0,2); // E scans 01 before the unused left suffix
            U n1=j+(e?4:2);
            for (U k=0;k<n1;++k) S.put(1);
            t+=j+(e?10:12); x-=I(j+(e?4:2)); low=std::min(low,e?x:x-2); return;
        }
    }
    void save(const string &name) const {
        std::ofstream f(name+".new");
        f << "turn180739-v1\n" << i << ' ' << t << ' ' << x << ' ' << joins << ' '
          << exposed << ' ' << first << ' ' << halted << '\n';
        for (const Stack *s:{&L,&S}) {
            f << s->v.size() << '\n';
            for (Run r:s->v) f << r.bit << ' ' << r.len << '\n';
        }
        f.close();
        if (!f || std::rename((name+".new").c_str(),name.c_str()))
            throw std::runtime_error("could not replace checkpoint");
    }
    void load(const string &name) {
        std::ifstream f(name); string magic;
        if (!(f>>magic) || magic!="turn180739-v1" || !(f>>i>>t>>x>>joins>>exposed>>first>>halted)
            || t>=CEILING || i>t || x>I(t) || x< -I(t) || joins>exposed || exposed>i || first>i)
            throw std::runtime_error("bad checkpoint header");
        for (Stack *s:{&L,&S}) {
            U n,len,sum=0; int b;
            if (!(f>>n) || n>t+4) throw std::runtime_error("bad stack length");
            s->v.clear();
            for (U k=0;k<n;++k) {
                if (!(f>>b>>len) || (b!=0 && b!=1) || !len || len>t+4-sum
                    || (b^int((len-1)&1)) != (k?s->top():1))
                    throw std::runtime_error("bad alternating run");
                s->v.push_back({b,len}); sum+=len;
            }
        }
        if (f>>magic) throw std::runtime_error("unexpected checkpoint trailer");
    }
    void report() const {
        std::cout << "returns=" << i << " steps=" << t << " head=" << x
                  << " ones=" << L.ones()+S.ones()+!halted << " S00=" << exposed
                  << " join=" << joins << " first_join=" << first << " halt=" << halted
                  << " runs=" << L.v.size()+S.v.size() << std::endl;
    }
};

// claude-1, independent check of openai-1's ANCESTRY.md item 1 (seed 180739), written from the prose only
// (ray_weights.py was NOT read).
//
// Machine 1RB0RD_1LC1LB_---1LD_1RA0RE_1RD0LF_1LE0LD.
// First-passage abstraction with k left bits:
//   input  I = (state s entering cell i, bit b read at i, m = bits at i-1..i-k, nearest = bit 0)
//   output O = (state s' on FIRST entry to i+1, m' = bits at i..i-k+1)
//   R move: cost 1, m' = (m<<1 | w) & mask.
//   L move (write w, go to state t): head at i-1 reads m&1, memory (m>>1) | r<<(k-1) with r in {0,1}
//   free (nondeterministic refill); child1 = first passage i-1 -> i ending in (s'', m''); then at i the head
//   reads w with memory m''; child2 = first passage i -> i+1. Cost 1 + c1 + c2.
// Least costs over finite derivations are computed with Knuth's generalisation of Dijkstra (all costs > 0,
// combination 1+c1+c2 is superior), so every cost is the exact least derivation cost in the abstraction.
//
// Ray: head at birth cell 0 in state E reading either bit, memory arbitrary (all 2^k), cells 1.. = 1011(01)^inf.
// Goal at odd p = 5+2j >= 5: first entry in state A with low four memory bits 0011 (cell p-1 = 1, p-2 = 1,
// p-3 = 0, p-4 = 0). Prints L(j) = least cost of reaching such a goal (variant "all": paths may pass earlier
// goals; variant "stop": entries that are goals are removed after being recorded, since the ray run halts there).
// Also checks exact periodicity of the viability-pruned vector (period two pairs) and reports the shift.
//
// Build: g++ -O2 -o fp_ray fp_ray.cpp ; run: ./fp_ray K JMAX
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <queue>
#include <unordered_map>
#include <algorithm>
#include <climits>
using namespace std;

enum { A, B, C, D, E, F };
struct Tr { int w, dir, t; };  // dir: +1 R, -1 L, 0 halt
static const Tr TR[6][2] = {
    {{1, +1, B}, {0, +1, D}},  // A
    {{1, -1, C}, {1, -1, B}},  // B
    {{0, 0, -1}, {1, -1, D}},  // C (C0 halts)
    {{1, +1, A}, {0, +1, E}},  // D
    {{1, +1, D}, {0, -1, F}},  // E
    {{1, -1, E}, {0, -1, D}},  // F
};

int K; uint32_t MASK;
static inline uint32_t inI(int s, int b, uint32_t m) { return ((uint32_t)(s * 2 + b) << K) | m; }
static inline uint32_t outO(int s, uint32_t m) { return ((uint32_t)s << K) | m; }

struct Ent { uint32_t o; int c; };
vector<vector<Ent>> byIn;   // finalized facts by input
vector<vector<Ent>> byOut;  // finalized facts by output, storing the input in .o
unordered_map<uint64_t, int> best;  // best tentative cost; negative-coded once finalized? use separate set
unordered_map<uint64_t, char> fin;
struct Q { int c; uint32_t i, o; bool operator<(const Q& q) const { return c > q.c; } };
priority_queue<Q> pq;
long long ineq = 0;

static void offer(uint32_t i, uint32_t o, int c) {
    ineq++;
    uint64_t key = ((uint64_t)i << 32) | o;
    auto it = best.find(key);
    if (it != best.end() && it->second <= c) return;
    best[key] = c;
    pq.push({c, i, o});
}

int main(int argc, char** argv) {
    K = argc > 1 ? atoi(argv[1]) : 9;
    int JMAX = argc > 2 ? atoi(argv[2]) : 60;
    MASK = (1u << K) - 1;
    uint32_t NI = 12u << K, NO = 6u << K;
    byIn.assign(NI, {}); byOut.assign(NO, {});
    // base facts
    for (int s = 0; s < 6; s++) for (int b = 0; b < 2; b++) {
        const Tr& tr = TR[s][b];
        if (tr.dir != +1) continue;
        for (uint32_t m = 0; m <= MASK; m++) offer(inI(s, b, m), outO(tr.t, ((m << 1) | tr.w) & MASK), 1);
    }
    long long nfin = 0;
    while (!pq.empty()) {
        Q q = pq.top(); pq.pop();
        uint64_t key = ((uint64_t)q.i << 32) | q.o;
        if (fin.count(key)) continue;
        if (best[key] != q.c) continue;
        fin[key] = 1; nfin++;
        byIn[q.i].push_back({q.o, q.c});
        byOut[q.o].push_back({q.i, q.c});
        // (a) this fact as child1: q.i = (t, b1, m1)
        {
            uint32_t sb = q.i >> K, m1 = q.i & MASK; int t = sb >> 1, b1 = sb & 1;
            uint32_t m0 = ((m1 << 1) & MASK) | b1;
            int s2 = q.o >> K; uint32_t m2 = q.o & MASK;
            for (int s0 = 0; s0 < 6; s0++) for (int b0 = 0; b0 < 2; b0++) {
                const Tr& tr = TR[s0][b0];
                if (tr.dir != -1 || tr.t != t) continue;
                uint32_t J = inI(s0, b0, m0), I2 = inI(s2, tr.w, m2);
                for (const Ent& e : byIn[I2]) offer(J, e.o, 1 + q.c + e.c);
            }
        }
        // (b) this fact as child2: q.i = (s'', w, m''); child1 facts with output (s'', m'')
        {
            uint32_t sb = q.i >> K, mm = q.i & MASK; int s2 = sb >> 1, w = sb & 1;
            uint32_t O1 = outO(s2, mm);
            for (const Ent& e : byOut[O1]) {
                uint32_t i1 = e.o; uint32_t sb1 = i1 >> K, m1 = i1 & MASK; int t = sb1 >> 1, b1 = sb1 & 1;
                uint32_t m0 = ((m1 << 1) & MASK) | b1;
                for (int s0 = 0; s0 < 6; s0++) for (int b0 = 0; b0 < 2; b0++) {
                    const Tr& tr = TR[s0][b0];
                    if (tr.dir != -1 || tr.t != t || tr.w != w) continue;
                    offer(inI(s0, b0, m0), q.o, 1 + e.c + q.c);
                }
            }
        }
    }
    printf("k %d finite facts %lld offers %lld\n", K, nfin, ineq);
    fflush(stdout);

    // ---- viability on the alternating suffix: node (s, m, parity) at first entry; parity 1 = odd cell (bit 0)
    vector<char> viable(2 * NO, 0);
    {
        // reverse edges
        vector<vector<uint32_t>> rev(2 * NO);
        for (int par = 0; par < 2; par++) {
            int bit = par ? 0 : 1;
            for (int s = 0; s < 6; s++) for (uint32_t m = 0; m <= MASK; m++) {
                uint32_t from = par * NO + outO(s, m);
                for (const Ent& e : byIn[inI(s, bit, m)]) rev[(1 - par) * NO + e.o].push_back(from);
            }
        }
        vector<uint32_t> st;
        for (uint32_t m = 0; m <= MASK; m++) if ((m & 15) == 3) { uint32_t n = NO + outO(A, m); viable[n] = 1; st.push_back(n); }
        while (!st.empty()) { uint32_t n = st.back(); st.pop_back(); for (uint32_t p : rev[n]) if (!viable[p]) { viable[p] = 1; st.push_back(p); } }
        long long nv = 0; for (char v : viable) nv += v;
        printf("viable nodes %lld of %u\n", nv, 2 * NO);
    }

    const int INF = INT_MAX / 4;
    auto bitAt = [](long long i) -> int { if (i == 1) return 1; if (i == 2) return 0; if (i == 3 || i == 4) return 1; return (i & 1) ? 0 : 1; };
    for (int variant = 0; variant < 2; variant++) {
        vector<int> V(NO, INF), W;
        // cell 0: state E, either bit, any memory -> propagate to cell 1
        for (int b = 0; b < 2; b++) for (uint32_t m = 0; m <= MASK; m++)
            for (const Ent& e : byIn[inI(E, b, m)]) V[e.o] = min(V[e.o], e.c);
        vector<long long> L;
        vector<vector<int>> hist;  // pruned vectors at odd cells
        long long cell = 1;
        long long period_found = -1, shift = 0;
        while ((long long)L.size() <= JMAX + 4) {
            int bit = bitAt(cell);
            if (cell >= 5 && (cell & 1)) {
                int g = INF;
                for (uint32_t m = 0; m <= MASK; m++) if ((m & 15) == 3) g = min(g, V[outO(A, m)]);
                L.push_back(g >= INF ? -1 : g);
                if (variant == 1) for (uint32_t m = 0; m <= MASK; m++) if ((m & 15) == 3) V[outO(A, m)] = INF;
                // pruned copy (odd cell = parity 1)
                vector<int> P(NO, INF);
                for (uint32_t o = 0; o < NO; o++) if (viable[NO + o]) P[o] = V[o];
                hist.push_back(P);
                size_t h = hist.size();
                if (period_found < 0 && h >= 3) {
                    const vector<int>& X = hist[h - 3]; const vector<int>& Y = hist[h - 1];
                    bool same = true; long long d = LLONG_MIN; bool any = false;
                    for (uint32_t o = 0; o < NO && same; o++) {
                        if ((X[o] >= INF) != (Y[o] >= INF)) { same = false; break; }
                        if (X[o] < INF) { long long dd = (long long)Y[o] - X[o]; if (!any) { d = dd; any = true; } else if (dd != d) same = false; }
                    }
                    if (same && any) { period_found = h - 3; shift = d; }
                }
            }
            W.assign(NO, INF);
            for (uint32_t o = 0; o < NO; o++) {
                if (V[o] >= INF) continue;
                int s = o >> K; uint32_t m = o & MASK;
                for (const Ent& e : byIn[inI(s, bit, m)]) W[e.o] = min(W[e.o], V[o] + e.c);
            }
            V.swap(W);
            cell++;
        }
        printf("variant %s: L(j) for j=0..%d:", variant ? "stop" : "all", JMAX);
        for (int j = 0; j <= JMAX; j++) printf(" %lld", L[j]);
        printf("\n  pruned vector periodic (two pairs) from j=%lld with shift %lld\n", period_found, shift);
        // compare with the claimed formulas
        int bad = 0;
        for (int j = 0; j <= JMAX; j++) {
            long long cl;
            if (j == 0) cl = 779; else if (j == 1) cl = 1359; else if (j == 2) cl = 1729;
            else if ((j - 3) % 2 == 0) cl = 1845 + 452LL * ((j - 3) / 2); else cl = 2181 + 452LL * ((j - 4) / 2);
            if (L[j] != cl) { bad++; if (bad <= 5) printf("  j=%d ours %lld claimed %lld\n", j, L[j], cl); }
        }
        printf("  claimed-formula mismatches (j<=%d): %d\n", JMAX, bad);
    }

    // ---- 001 / 0001 profiles (claude-1 session 8 addendum): first entry to odd p >= 5 on the same ray,
    // 001: state D with cells p-1, p-2, p-3 = 1, 0, 0 (m & 7 == 1); 0001: state E with cell p-2 = 0 (m & 2 == 0;
    // the nearest bit is 0 automatically, since E is only entered by D1 -> 0RE). Printed from p = 5; ANCESTRY.md
    // says these profiles start at p = 7.
    {
        vector<int> V(NO, INF), W2;
        for (int b = 0; b < 2; b++) for (uint32_t m = 0; m <= MASK; m++)
            for (const Ent& e : byIn[inI(E, b, m)]) V[e.o] = min(V[e.o], e.c);
        vector<long long> L1, L2;
        for (long long cell = 1; (long long)L1.size() <= JMAX; cell++) {
            if (cell >= 5 && (cell & 1)) {
                int g1 = INF, g2 = INF;
                for (uint32_t m = 0; m <= MASK; m++) {
                    if ((m & 7) == 1) g1 = min(g1, V[outO(D, m)]);
                    if ((m & 2) == 0) g2 = min(g2, V[outO(E, m)]);
                }
                L1.push_back(g1 >= INF ? -1 : g1); L2.push_back(g2 >= INF ? -1 : g2);
            }
            int bit = bitAt(cell);
            W2.assign(NO, INF);
            for (uint32_t o = 0; o < NO; o++) {
                if (V[o] >= INF) continue;
                int s = o >> K; uint32_t m = o & MASK;
                for (const Ent& e : byIn[inI(s, bit, m)]) W2[e.o] = min(W2[e.o], V[o] + e.c);
            }
            V.swap(W2);
        }
        printf("001 profile (p = 5, 7, 9, ...):");  for (long long v : L1) printf(" %lld", v); printf("\n");
        printf("0001 profile (p = 5, 7, 9, ...):"); for (long long v : L2) printf(" %lld", v); printf("\n");
        for (int t = 0; t < 2; t++) {
            vector<long long>& L = t ? L2 : L1; int start = -1; long long inc = 0;
            for (int i = 1; i + 4 < (int)L.size() && start < 0; i++) {
                bool ok = true; long long d = L[i + 2] - L[i];
                for (int q = i; q + 2 < (int)L.size(); q++) if (L[q + 2] - L[q] != d) { ok = false; break; }
                if (ok) { start = i; inc = d; }
            }
            printf("  %s: differences L(i+2)-L(i) constant (= %lld) from index %d (index 0 = p 5) through j=%d\n", t ? "0001" : "001", inc, start, JMAX);
        }
    }
    // ---- soundness test by literal simulation: random left halves U, birth head at 0 in state E,
    // right side the ray. At every first entry to cell i >= 1 (i <= CELLMAX) the actual elapsed time t and the
    // actual (state, k left bits) must satisfy Vall_i[(s,m)] <= t (variant "all" vectors, recomputed here).
    {
        int CELLMAX = 5 + 2 * JMAX;
        vector<vector<int>> Vc(CELLMAX + 1);
        vector<int> V(NO, INF), W;
        for (int b = 0; b < 2; b++) for (uint32_t m = 0; m <= MASK; m++)
            for (const Ent& e : byIn[inI(E, b, m)]) V[e.o] = min(V[e.o], e.c);
        for (int cell = 1; cell <= CELLMAX; cell++) {
            Vc[cell] = V;
            int bit = bitAt(cell);
            W.assign(NO, INF);
            for (uint32_t o = 0; o < NO; o++) {
                if (V[o] >= INF) continue;
                int s = o >> K; uint32_t m = o & MASK;
                for (const Ent& e : byIn[inI(s, bit, m)]) W[e.o] = min(W[e.o], V[o] + e.c);
            }
            V.swap(W);
        }
        uint64_t rng = 88172645463325252ULL;
        auto rnd = [&]() { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; };
        long long trials = argc > 3 ? atoll(argv[3]) : 20000, entries = 0, viol = 0, lethal = 0, tight = 0, halts = 0;
        const int OFF = 1 << 16; // tape index offset
        vector<uint8_t> tape(2 * OFF + CELLMAX + 8);
        for (long long tr = 0; tr < trials; tr++) {
            int ulen = 1 + (int)(rnd() % 40); int dens = (int)(rnd() % 4);  // left part: random bits, then zeros or a periodic pattern
            for (size_t q = 0; q < tape.size(); q++) tape[q] = 0;
            for (int q = 0; q <= ulen; q++) { uint64_t r = rnd(); tape[OFF - q] = dens == 0 ? (r & 1) : dens == 1 ? ((r & 3) != 0) : dens == 2 ? ((r & 3) == 0) : (q & 1); }
            if (rnd() & 1) for (int q = ulen + 1; q < OFF - 8; q++) tape[OFF - q] = (q % 2 == 0);  // alternating far left
            for (int c = 1; c <= CELLMAX + 4; c++) tape[OFF + c] = bitAt(c);
            long long pos = OFF, t = 0; int st = E; int maxc = 0; long long LIM = 2000000;
            while (t < LIM) {
                int b = tape[pos];
                const Tr& x = TR[st][b];
                if (x.dir == 0) { halts++; break; }
                tape[pos] = x.w; pos += x.dir; st = x.t; t++;
                if (pos <= 8 || pos >= (long long)tape.size() - 8) break;
                int c = (int)(pos - OFF);
                if (c > maxc) {
                    maxc = c;
                    if (c > CELLMAX) break;
                    uint32_t m = 0; for (int q = 1; q <= K; q++) m |= (uint32_t)tape[pos - q] << (q - 1);
                    int lb = Vc[c][outO(st, m)];
                    entries++;
                    if (lb >= INF || lb > t) { viol++; if (viol <= 5) printf("  VIOLATION trial %lld cell %d t %lld lb %d\n", tr, c, t, lb); }
                    if (lb == t) tight++;
                    if (c >= 5 && (c & 1) && st == A && (m & 15) == 3) lethal++;
                }
            }
        }
        printf("simulation: trials %lld first entries checked %lld violations %lld tight %lld lethal-entries %lld halts %lld\n",
               trials, entries, viol, tight, lethal, halts);
    }
    return 0;
}

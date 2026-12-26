// Independent check: count powerful numbers strictly between k^2 and (k+1)^2.
// Powerful n = a^2 b^3 uniquely with b squarefree, so #{powerful <= N} = sum_{b sqfree, b^3<=N} isqrt(N/b^3).
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
typedef unsigned __int128 u128;
static uint64_t isqrt128(u128 n){ uint64_t x=(uint64_t)sqrtl((long double)n); while((u128)x*x>n) x--; while((u128)(x+1)*(x+1)<=n) x++; return x; }
static uint64_t icbrt128(u128 n){ uint64_t x=(uint64_t)cbrtl((long double)n); while((u128)x*x*x>n) x--; while((u128)(x+1)*(x+1)*(x+1)<=n) x++; return x; }
int main(int argc,char**argv){
  uint64_t k=strtoull(argv[1],0,10);
  u128 lo=(u128)k*k, hi=(u128)(k+1)*(k+1)-1;   // count in (lo, hi]  == strictly between squares
  uint64_t B=icbrt128(hi);
  char *sf=malloc(B+1); for(uint64_t i=0;i<=B;i++) sf[i]=1;
  for(uint64_t p=2;p*p<=B;p++) for(uint64_t m=p*p;m<=B;m+=p*p) sf[m]=0;
  uint64_t cnt=0;
  for(uint64_t b=1;b<=B;b++) if(sf[b]){ u128 b3=(u128)b*b*b; cnt += isqrt128(hi/b3) - isqrt128(lo/b3); }
  printf("k=%llu powerful strictly between k^2 and (k+1)^2: %llu\n",(unsigned long long)k,(unsigned long long)cnt);
  return 0;
}

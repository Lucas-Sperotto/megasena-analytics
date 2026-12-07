/* GPL-3.0: deterministic experiment kernel shared by CPU and CUDA. */
#ifndef MEGASENA_KERNEL_H
#define MEGASENA_KERNEL_H
#include <stdint.h>
#ifdef __CUDACC__
#define HD __host__ __device__
#else
#define HD
#endif
#define TOTAL_DRAWS UINT64_C(50063860)
#define MAX_TRIALS UINT64_C(1000000000000)
static HD inline uint64_t mix64(uint64_t x) {
    x=(x^(x>>30))*UINT64_C(0xbf58476d1ce4e5b9);
    x=(x^(x>>27))*UINT64_C(0x94d049bb133111eb);
    return x^(x>>31);
}
static HD inline uint64_t next64(uint64_t *state) {
    *state+=UINT64_C(0x9e3779b97f4a7c15);
    return mix64(*state);
}
static HD inline uint64_t bounded(uint64_t *state,uint64_t bound) {
    uint64_t threshold=(UINT64_C(0)-bound)%bound;
    uint64_t r;
    do { r=next64(state); } while(r<threshold);
    return r%bound;
}
static HD inline unsigned simulation_hit(uint64_t seed,uint64_t index) {
    uint64_t state=mix64(seed^mix64(index));
    uint64_t chosen=0;
    unsigned count=0,hits=0;
    while(count<6) {
        unsigned n=(unsigned)bounded(&state,60);
        uint64_t bit=UINT64_C(1)<<n;
        if(chosen&bit) continue;
        chosen|=bit; ++count;
        if(n<6) ++hits;
    }
    return hits;
}
static HD inline uint64_t choose_small(unsigned n,unsigned k) {
    if(k>n) return 0;
    uint64_t v=1;
    for(unsigned i=1;i<=k;++i) v=v*(n-i+1)/i;
    return v;
}
/* Lexicographic unranking: bijection over all 6-of-60 draws. */
static HD inline unsigned enumeration_hit(uint64_t rank) {
    unsigned start=0,hits=0;
    for(unsigned k=6;k>0;--k) {
        for(unsigned n=start;n<=60-k;++n) {
            uint64_t block=choose_small(59-n,k-1);
            if(rank<block) { hits+=(n<6); start=n+1; break; }
            rank-=block;
        }
    }
    return hits;
}
static HD inline unsigned hit(uint64_t seed,uint64_t index,int enumerate) {
    return enumerate?enumeration_hit(index):simulation_hit(seed,index);
}
#endif

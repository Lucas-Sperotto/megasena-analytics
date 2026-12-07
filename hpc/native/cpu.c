/* Compile as C11 or C++17; optional OpenMP. */
#define _POSIX_C_SOURCE 200809L
#include "cli.h"
#include <time.h>
#ifdef _OPENMP
#include <omp.h>
#endif
static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return (double)t.tv_sec+(double)t.tv_nsec/1e9;
}
int main(int argc,char **argv) {
    Config c; if(!config(argc,argv,&c)) { fputs("Usage: MODE TRIALS SEED\n",stderr); return 2; }
    uint64_t hist[7]={0}; unsigned workers=1;
    double start=now();
#ifdef _OPENMP
#pragma omp parallel
    {
        uint64_t local[7]={0};
#pragma omp single
        workers=(unsigned)omp_get_num_threads();
#pragma omp for schedule(static)
        for(uint64_t i=0;i<c.trials;++i) ++local[hit(c.seed,i,c.enumerate)];
#pragma omp critical
        for(unsigned k=0;k<7;++k) hist[k]+=local[k];
    }
    const char *backend="openmp";
#else
    for(uint64_t i=0;i<c.trials;++i) ++hist[hit(c.seed,i,c.enumerate)];
#ifdef __cplusplus
    const char *backend="cpp";
#else
    const char *backend="c";
#endif
#endif
    print_result(backend,c,hist,now()-start,workers);
    return 0;
}

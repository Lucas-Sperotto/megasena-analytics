#ifndef MEGASENA_CLI_H
#define MEGASENA_CLI_H
#include <errno.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "kernel.h"
typedef struct { uint64_t trials,seed; int enumerate; } Config;
static inline int parse_u64(const char *s,uint64_t *v) {
    if(!s || !*s) return 0;
    for(const char *p=s;*p;++p) if(*p<'0'||*p>'9') return 0;
    errno=0; char *end=NULL; unsigned long long value=strtoull(s,&end,10);
    if(errno||*end||value>UINT64_MAX) return 0;
    *v=(uint64_t)value; return 1;
}
static inline int config(int argc,char **argv,Config *c) {
    if(argc!=4 || !parse_u64(argv[2],&c->trials) || !parse_u64(argv[3],&c->seed)) return 0;
    if(strcmp(argv[1],"simulate")==0) c->enumerate=0;
    else if(strcmp(argv[1],"enumerate")==0) c->enumerate=1;
    else return 0;
    return c->trials>0 && c->trials<=(c->enumerate?TOTAL_DRAWS:MAX_TRIALS);
}
static inline void print_result(const char *backend,Config c,const uint64_t *hist,double seconds,unsigned workers) {
    printf("{\"backend\":\"%s\",\"mode\":\"%s\",\"trials\":%" PRIu64 ",\"seed\":%" PRIu64 ",\"workers\":%u,\"seconds\":%.9f,\"hits\":[",backend,c.enumerate?"enumerate":"simulate",c.trials,c.seed,workers,seconds);
    for(unsigned k=0;k<7;++k) printf("%s%" PRIu64,k?",":"",hist[k]);
    puts("]}");
}
#endif

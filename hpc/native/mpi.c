/* MPI partitions the global trial index; no rank-specific RNG. */
#include "cli.h"
#include <mpi.h>
int main(int argc,char **argv) {
    MPI_Init(&argc,&argv);
    int rank,size;
    MPI_Comm_rank(MPI_COMM_WORLD,&rank); MPI_Comm_size(MPI_COMM_WORLD,&size);
    Config c;
    if(!config(argc,argv,&c)) {
        if(rank==0) fputs("Usage: MODE TRIALS SEED\n",stderr);
        MPI_Finalize(); return 2;
    }
    uint64_t hist[7]={0},all[7]={0};
    uint64_t q=c.trials/(uint64_t)size,r=c.trials%(uint64_t)size;
    uint64_t first=(uint64_t)rank*q+((uint64_t)rank<r?(uint64_t)rank:r);
    uint64_t count=q+((uint64_t)rank<r);
    MPI_Barrier(MPI_COMM_WORLD);
    double start=MPI_Wtime();
    for(uint64_t j=0;j<count;++j) ++hist[hit(c.seed,first+j,c.enumerate)];
    MPI_Reduce(hist,all,7,MPI_UINT64_T,MPI_SUM,0,MPI_COMM_WORLD);
    double elapsed=MPI_Wtime()-start,maximum=0;
    MPI_Reduce(&elapsed,&maximum,1,MPI_DOUBLE,MPI_MAX,0,MPI_COMM_WORLD);
    if(rank==0) print_result("mpi",c,all,maximum,(unsigned)size);
    MPI_Finalize(); return 0;
}

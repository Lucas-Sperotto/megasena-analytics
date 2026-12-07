/* CUDA grid-stride kernel; per-block histogram, 64-bit global counts. */
#include "cli.h"
#include <cuda_runtime.h>
#include <chrono>
#define CHECK(call) do { cudaError_t e=(call); if(e!=cudaSuccess){fprintf(stderr,"%s: %s\n",#call,cudaGetErrorString(e)); return 1;} } while(0)
__global__ void run_kernel(Config c,unsigned long long *hist) {
    __shared__ unsigned long long local[7];
    if(threadIdx.x<7) local[threadIdx.x]=0;
    __syncthreads();
    uint64_t first=(uint64_t)blockIdx.x*blockDim.x+threadIdx.x;
    uint64_t stride=(uint64_t)gridDim.x*blockDim.x;
    for(uint64_t i=first;i<c.trials;i+=stride) atomicAdd(&local[hit(c.seed,i,c.enumerate)],1ULL);
    __syncthreads();
    if(threadIdx.x<7) atomicAdd(&hist[threadIdx.x],local[threadIdx.x]);
}
int main(int argc,char **argv) {
    Config c; if(!config(argc,argv,&c)) {fputs("Usage: MODE TRIALS SEED\n",stderr);return 2;}
    int device=0; cudaDeviceProp props;
    CHECK(cudaGetDevice(&device)); CHECK(cudaGetDeviceProperties(&props,device));
    unsigned blocks=(unsigned)(props.multiProcessorCount*8), threads=256;
    unsigned long long *device_hist=nullptr,host[7]={0};
    CHECK(cudaMalloc((void**)&device_hist,sizeof(host)));
    CHECK(cudaMemset(device_hist,0,sizeof(host)));
    auto start=std::chrono::steady_clock::now();
    run_kernel<<<blocks,threads>>>(c,device_hist);
    CHECK(cudaGetLastError()); CHECK(cudaDeviceSynchronize());
    CHECK(cudaMemcpy(host,device_hist,sizeof(host),cudaMemcpyDeviceToHost));
    double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
    CHECK(cudaFree(device_hist));
    uint64_t hist[7]; for(unsigned k=0;k<7;++k) hist[k]=(uint64_t)host[k];
    print_result("cuda",c,hist,elapsed,blocks*threads); return 0;
}

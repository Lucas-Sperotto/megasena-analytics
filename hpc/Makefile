CC ?= gcc
CXX ?= g++
MPICC ?= mpicc
NVCC ?= nvcc
CFLAGS ?= -O3 -std=c11 -Wall -Wextra
CXXFLAGS ?= -O3 -std=c++17 -Wall -Wextra
NVFLAGS ?= -O3 -std=c++17
BIN := bin
HEAD := native/kernel.h native/cli.h
.PHONY: all cpu mpi cuda clean
all: cpu
cpu: $(BIN)/c $(BIN)/cpp $(BIN)/openmp
mpi: $(BIN)/mpi
cuda: $(BIN)/cuda
$(BIN):
	mkdir -p $@
$(BIN)/c: native/cpu.c $(HEAD) | $(BIN)
	$(CC) $(CFLAGS) $< -o $@
$(BIN)/cpp: native/cpu.c $(HEAD) | $(BIN)
	$(CXX) $(CXXFLAGS) -x c++ $< -o $@
$(BIN)/openmp: native/cpu.c $(HEAD) | $(BIN)
	$(CC) $(CFLAGS) -fopenmp $< -o $@
$(BIN)/mpi: native/mpi.c $(HEAD) | $(BIN)
	$(MPICC) $(CFLAGS) $< -o $@
$(BIN)/cuda: native/cuda.cu $(HEAD) | $(BIN)
	$(NVCC) $(NVFLAGS) $< -o $@
clean:
	rm -f $(BIN)/c $(BIN)/cpp $(BIN)/openmp $(BIN)/mpi $(BIN)/cuda

# profiler/collector — CUPTI Activity 커널 트레이서
# 빌드 명령은 kernel_tracer.c 헤더 주석과 같음
CUDA ?= /usr/local/cuda

kernel_tracer.so: kernel_tracer.c
	gcc -shared -fPIC -O2 kernel_tracer.c -o kernel_tracer.so \
	  -I$(CUDA)/extras/CUPTI/include -I$(CUDA)/include \
	  -L$(CUDA)/extras/CUPTI/lib64 -lcupti

clean:
	rm -f kernel_tracer.so

.PHONY: clean

import subprocess

def get_gpu_usage():
    try:
        # Run nvidia-smi to get usage percentage and memory usage
        # format: utilization.gpu, memory.used, memory.total
        result = subprocess.check_output(
            ['nvidia-smi', '--query-gpu=utilization.gpu,memory.used,memory.total', '--format=csv,nounits,noheader'],
            encoding='utf-8'
        )
        
        # Result looks like: "15, 400, 4096"
        data = result.strip().split(',')
        
        gpu_percent = int(data[0])
        mem_used = int(data[1])
        mem_total = int(data[2])
        
        return gpu_percent, mem_used, mem_total

    except (FileNotFoundError, subprocess.CalledProcessError, ValueError):
        # If nvidia-smi is missing or GPU is sleeping (common on laptops)
        return 0, 0, 0

if __name__ == "__main__":
    print(get_gpu_usage())
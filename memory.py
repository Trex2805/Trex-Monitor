# memory.py

def get_ram_usage():
    # 1. Open the file where Linux stores memory data
    # /proc/meminfo is a virtual file that updates in real-time
    with open('/proc/meminfo', 'r') as f:
        lines = f.readlines()

    # 2. Parse the specific lines we need
    # We need 'MemTotal' (total RAM) and 'MemAvailable' (free RAM)
    total_mem = 0
    available_mem = 0

    for line in lines:
        if 'MemTotal' in line:
            # The line looks like: "MemTotal:        16306500 kB"
            # split() breaks it into parts, we take the number (index 1)
            total_mem = int(line.split()[1])
        elif 'MemAvailable' in line:
            available_mem = int(line.split()[1])

    # 3. Calculate Used Memory
    # Used = Total - Available
    used_mem = total_mem - available_mem
    
    # 4. Convert from Kilobytes (kB) to Gigabytes (GB) for readability
    # 1 GB = 1024 * 1024 kB
    total_gb = total_mem / 1024 / 1024
    used_gb = used_mem / 1024 / 1024
    
    return total_gb, used_gb

# --- Main Execution ---
if __name__ == "__main__":
    total, used = get_ram_usage()
    
    # Print formatted output (2 decimal places)
    print(f"Total RAM: {total:.2f} GB")
    print(f"Used RAM:  {used:.2f} GB")
    
    # Calculate percentage
    percent = (used / total) * 100
    print(f"Usage:     {percent:.1f}%")
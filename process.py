import os

def get_processes():
    # 1. Get ALL process IDs (remove the [:50] limit)
    # We need to scan everything to find where Steam/Brave are hiding
    all_pids = [pid for pid in os.listdir('/proc') if pid.isdigit()]
    
    process_list = []
    
    for pid in all_pids:
        try:
            # We open the 'status' file for every single process
            with open(f'/proc/{pid}/status', 'r') as f:
                content = f.read() # Read entire file at once for speed
            
            # Default values
            name = "Unknown"
            state = "?"
            memory_kb = 0
            
            # Simple manual parsing (faster than loop)
            lines = content.split('\n')
            for line in lines:
                if line.startswith("Name:"):
                    name = line.split()[1]
                elif line.startswith("State:"):
                    state = line.split()[1]
                elif line.startswith("VmRSS:"):
                    # This is the physical RAM usage
                    parts = line.split()
                    if len(parts) >= 2:
                        memory_kb = int(parts[1])
                    break # Stop reading once we have RAM (Optimization)

            # Filter: Only show processes using more than 10MB of RAM
            # This filters out thousands of tiny system processes to keep it fast
            if memory_kb > 10000: 
                process_list.append({
                    "pid": pid,
                    "name": name,
                    "state": state,
                    "memory_kb": memory_kb
                })
            
        except (FileNotFoundError, IndexError, ValueError, IOError):
            # Processes die very fast, so if one vanishes, just skip it
            continue

    # 2. Sort by RAM usage (Heavy apps to the top)
    process_list.sort(key=lambda x: x['memory_kb'], reverse=True)
            
    return process_list

if __name__ == "__main__":
    # Test output
    print(f"Found {len(get_processes())} heavy processes.")
    for p in get_processes()[:5]:
        print(f"{p['name']} - {p['memory_kb']/1024:.2f} MB")
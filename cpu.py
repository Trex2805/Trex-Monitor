import time

def get_cpu_stats():
    # /proc/stat contains the raw CPU counters
    with open('/proc/stat', 'r') as f:
        line = f.readline()
    parts = line.split()
    
    # Sum all parts to get "Total Time"
    total_time = sum(int(i) for i in parts[1:])
    # Idle Time is the 4th index (user, nice, system, idle...)
    idle_time = int(parts[4])
    
    return total_time, idle_time

def calculate_cpu_usage():
    # SNAPSHOT 
    total1, idle1 = get_cpu_stats()
    
    # CRITICAL: We must wait for time to pass, or else delta is 0
    time.sleep(1)
    
    # SNAPSHOT 2
    total2, idle2 = get_cpu_stats()
    
    # CALCULATE THE DIFFERENCE (Delta)
    delta_total = total2 - total1
    delta_idle = idle2 - idle1
    
    # --- SAFETY CHECK (Product Thinking) ---
    # If the computer is super fast or sleep failed, delta_total might be 0.
    # We must prevent division by zero.
    if delta_total == 0:
        return 0.0
    
    # CPU Usage formula
    usage = (delta_total - delta_idle) / delta_total * 100
    
    return usage

if __name__ == "__main__":
    # Test only if running this file directly
    print(f"CPU Usage: {calculate_cpu_usage():.1f}%")
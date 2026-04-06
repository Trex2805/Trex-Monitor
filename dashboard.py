#!/usr/bin/env python3
import os
import sys
import curses
import time
import socket
import platform
import signal

# PATH SETUP
script_dir = os.path.dirname(os.path.realpath(__file__))
sys.path.append(script_dir)

import cpu
import memory
import process
import gpu

# --- CONFIGURATION ---
HISTORY_SIZE = 60
cpu_history = [0] * HISTORY_SIZE
ram_history = [0] * HISTORY_SIZE
gpu_history = [0] * HISTORY_SIZE

# --- ASCII LOGO (TREX) ---
TREX_LOGO = [
    "  _____   ___  ___ __  __",
    " |_   _| | _ \\| __|\\ \\/ /",
    "   | |   |   /| _|  >  < ",
    "   |_|   |_|_\\|___|/_/\\_\\"
]

def get_color(value):
    if value < 40: return 2
    if value < 75: return 5
    return 3

def draw_box(stdscr, y, x, height, width, title="", color=0):
    stdscr.attron(curses.color_pair(color))
    stdscr.addch(y, x, '╭')
    stdscr.addch(y, x + width - 1, '╮')
    stdscr.addch(y + height - 1, x, '╰')
    stdscr.addch(y + height - 1, x + width - 1, '╯')
    stdscr.addstr(y, x + 1, '─' * (width - 2))
    stdscr.addstr(y + height - 1, x + 1, '─' * (width - 2))
    for i in range(1, height - 1):
        stdscr.addch(y + i, x, '│')
        stdscr.addch(y + i, x + width - 1, '│')
    if title:
        safe_title = f" {title} "[:width-2]
        stdscr.addstr(y, x + 2, safe_title, curses.A_BOLD)
    stdscr.attroff(curses.color_pair(color))

def draw_sparkline(stdscr, y, x, width, data_list, color_pair):
    levels = " ▂▃▄▅▆▇█"
    display_data = data_list[-width:]
    if not display_data: return
    min_val = min(display_data); max_val = max(display_data)
    if max_val == min_val: max_val += 1
    if (max_val - min_val) < 10: max_val = min_val + 10

    for i, value in enumerate(display_data):
        normalized = (value - min_val) / (max_val - min_val)
        index = int(normalized * 7)
        index = max(0, min(7, index))
        try:
            stdscr.addch(y, x + i, levels[index], curses.color_pair(color_pair))
        except: pass

def kill_process_ui(stdscr, height, width):
    stdscr.nodelay(False) 
    curses.echo()
    curses.curs_set(1)
    
    popup_h, popup_w = 6, 40
    start_y = height // 2 - 3
    start_x = width // 2 - 20
    
    for i in range(popup_h):
        stdscr.addstr(start_y + i, start_x, " " * popup_w)
    
    draw_box(stdscr, start_y, start_x, popup_h, popup_w, "KILL PROCESS", 3)
    stdscr.addstr(start_y + 2, start_x + 2, "Enter PID to kill:")
    
    try:
        pid_str = stdscr.getstr(start_y + 3, start_x + 2, 20).decode('utf-8')
        if not pid_str.strip(): raise ValueError("Cancelled")
        pid = int(pid_str)
        os.kill(pid, signal.SIGTERM)
        stdscr.addstr(start_y + 4, start_x + 2, f"✔ SIGTERM sent to {pid}", curses.color_pair(2))
    except Exception as e:
        stdscr.addstr(start_y + 4, start_x + 2, "✖ Error/Invalid PID", curses.color_pair(3))
        
    stdscr.refresh()
    time.sleep(1.0)
    curses.noecho()
    curses.curs_set(0)
    stdscr.nodelay(True) 

def main(stdscr):
    curses.start_color()
    curses.use_default_colors()
    curses.curs_set(0)
    stdscr.nodelay(True)

    curses.init_pair(1, curses.COLOR_CYAN, -1)
    curses.init_pair(2, curses.COLOR_GREEN, -1)
    curses.init_pair(3, curses.COLOR_RED, -1)
    curses.init_pair(4, curses.COLOR_MAGENTA, -1)
    curses.init_pair(5, curses.COLOR_YELLOW, -1)

    hostname = socket.gethostname()
    kernel = platform.release()
    scroll_offset = 0

    while True:
        stdscr.clear()
        height, width = stdscr.getmaxyx()

        if height < 20 or width < 60:
            stdscr.addstr(0,0, "Terminal too small!", curses.color_pair(3))
            stdscr.refresh()
            time.sleep(0.5)
            continue

        # --- DRAW ASCII LOGO (Red) ---
        start_y = 1
        for i, line in enumerate(TREX_LOGO):
            # Centered text in Red (Color 3)
            stdscr.addstr(start_y + i, (width//2)-(len(line)//2), line, curses.color_pair(3) | curses.A_BOLD)

        # --- SUB HEADER ---
        sub = f"{hostname} | Linux {kernel}"
        stdscr.addstr(start_y + 5, (width//2)-(len(sub)//2), sub, curses.color_pair(1) | curses.A_DIM)

        # --- DATA FETCH ---
        cpu_cur = cpu.calculate_cpu_usage()
        mem_tot, mem_used = memory.get_ram_usage()
        mem_pct = (mem_used / mem_tot) * 100
        gpu_pct, gpu_mem, gpu_total = gpu.get_gpu_usage()

        cpu_history.append(cpu_cur)
        ram_history.append(mem_pct)
        gpu_history.append(gpu_pct)
        if len(cpu_history) > HISTORY_SIZE: cpu_history.pop(0)
        if len(ram_history) > HISTORY_SIZE: ram_history.pop(0)
        if len(gpu_history) > HISTORY_SIZE: gpu_history.pop(0)

        # --- LAYOUT ---
        col_width = (width // 3) - 1
        box_y = 8  # Start drawing boxes below the logo
        
        # 1. CPU
        draw_box(stdscr, box_y, 0, 8, col_width, "CPU", 1)
        c_col = get_color(cpu_cur)
        stdscr.addstr(box_y + 2, 2, f"{cpu_cur:>4.1f}%", curses.color_pair(c_col) | curses.A_BOLD)
        draw_sparkline(stdscr, box_y + 4, 2, col_width - 4, cpu_history, c_col)

        # 2. GPU
        draw_box(stdscr, box_y, col_width, 8, col_width, "GPU (RTX)", 1)
        g_col = get_color(gpu_pct)
        stdscr.addstr(box_y + 2, col_width + 2, f"{gpu_pct:>4.1f}%", curses.color_pair(g_col) | curses.A_BOLD)
        if gpu_total > 0:
            stdscr.addstr(box_y + 2, col_width + 10, f"{gpu_mem}M/{gpu_total}M", curses.A_DIM)
        draw_sparkline(stdscr, box_y + 4, col_width + 2, col_width - 4, gpu_history, g_col)

        # 3. RAM
        draw_box(stdscr, box_y, col_width * 2, 8, col_width, "RAM", 1)
        m_col = get_color(mem_pct)
        stdscr.addstr(box_y + 2, (col_width * 2) + 2, f"{mem_pct:>4.1f}%", curses.color_pair(m_col) | curses.A_BOLD)
        draw_sparkline(stdscr, box_y + 4, (col_width * 2) + 2, col_width - 4, ram_history, m_col)

        # --- PROCESS LIST ---
        proc_y = box_y + 8
        proc_h = height - proc_y - 1
        
        draw_box(stdscr, proc_y, 0, proc_h, width, "PROCESSES", 1)
        stdscr.addstr(proc_y + 1, 2, f" {'PID':<8} {'MEM':<10} {'STATE':<6} {'NAME'} ", curses.color_pair(1) | curses.A_REVERSE)

        procs = process.get_processes()
        visible_rows = proc_h - 3
        max_scroll = max(0, len(procs) - visible_rows)
        
        if scroll_offset > max_scroll: scroll_offset = max_scroll
        if scroll_offset < 0: scroll_offset = 0
        
        visible_procs = procs[scroll_offset : scroll_offset + visible_rows]

        for i, p in enumerate(visible_procs):
            mem_mb = p['memory_kb'] / 1024
            row_col = curses.color_pair(3) if mem_mb > 500 else curses.A_NORMAL
            line = f" {p['pid']:<8} {mem_mb:<10.1f} {p['state']:<6} {p['name']} "
            
            # Pad line to fix artifacts
            line = f"{line:<{width-4}}" 
            
            stdscr.addstr(proc_y + 2 + i, 2, line[:width-4], row_col)
            
            # Scrollbar
            if len(procs) > visible_rows:
                thumb = int((scroll_offset / len(procs)) * visible_rows)
                char = '█' if i == thumb else '│'
                stdscr.addch(proc_y + 2 + i, width - 2, char, curses.color_pair(1))

        # FOOTER
        footer = f" [Q] Quit | [K] Kill | Scroll: {scroll_offset}/{len(procs)} "
        stdscr.addstr(height-1, 2, footer, curses.color_pair(1) | curses.A_REVERSE)

        stdscr.refresh()
        
        key = stdscr.getch()
        if key == ord('q') or key == ord('Q'): break
        elif key == ord('k') or key == ord('K'): kill_process_ui(stdscr, height, width)
        elif key == curses.KEY_DOWN or key == ord('j'): 
             if scroll_offset < max_scroll: scroll_offset += 1
        elif key == curses.KEY_UP or key == ord('k'):
             if scroll_offset > 0: scroll_offset -= 1
        elif key == curses.KEY_NPAGE: scroll_offset += 10
        elif key == curses.KEY_PPAGE: scroll_offset -= 10

if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        sys.exit(0)
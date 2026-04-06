# 🦖 Trex Monitor Pro

Trex Monitor Pro is a lightweight, visually appealing terminal-based system monitoring tool for Linux (built for Ubuntu). It offers an easy-to-read dashboard showing real-time statistics for your PC's hardware with dynamic sparklines.

## ✨ Features
* **CPU, RAM & GPU Usage:** Real-time percentages and sparkline activity graphs.
* **Scrollable Process Manager:** View currently running processes.
* **Process Killing Capability:** Kill processes interactively directly from the UI.
* **Dynamic Color-Coding:** Values change color depending on system load (e.g. green for low usage, red for high usage).
* **Terminal UI:** Fast and relies purely on `curses`.

## ⚙️ Installation

1. Clone or copy the project to your local machine.
2. Ensure you have Python 3 installed.
3. Run the installer script requiring `sudo`:

```bash
chmod +x install.sh
sudo ./install.sh
```

## 🚀 Usage

Simply type `trex` from your terminal to launch the monitor at any time.

* Use `Arrow Keys` or `Page Up / Page Down` to scroll through the process list.
* Press `K` to interactively kill a process by PID.
* Press `Q` to instantly quit.

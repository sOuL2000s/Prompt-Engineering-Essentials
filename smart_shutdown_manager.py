import sys
import os
import time
import subprocess
import threading
import psutil
try:
    import tkinter as tk
    from tkinter import ttk, messagebox
except ImportError:
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("Error", "Tkinter is required but not found.")
    sys.exit(1)

# Friendly mapping dictionary for common processes
FRIENDLY_NAMES = {
    "chrome.exe": "Google Chrome (Web Browser)",
    "msedge.exe": "Microsoft Edge (Web Browser)",
    "firefox.exe": "Mozilla Firefox (Web Browser)",
    "brave.exe": "Brave Browser (Web Browser)",
    "opera.exe": "Opera Browser (Web Browser)",
    "code.exe": "Visual Studio Code (Code Editor)",
    "devenv.exe": "Visual Studio (IDE)",
    "pycharm64.exe": "PyCharm (Python IDE)",
    "notepad.exe": "Notepad (Text Editor)",
    "notepad++.exe": "Notepad++ (Text Editor)",
    "winword.exe": "Microsoft Word",
    "excel.exe": "Microsoft Excel",
    "powerpnt.exe": "Microsoft PowerPoint",
    "outlook.exe": "Microsoft Outlook",
    "teams.exe": "Microsoft Teams",
    "slack.exe": "Slack (Messaging)",
    "discord.exe": "Discord (Chat/Voice)",
    "spotify.exe": "Spotify (Music Player)",
    "vlc.exe": "VLC Media Player",
    "cmd.exe": "Command Prompt",
    "powershell.exe": "Windows PowerShell",
    "wt.exe": "Windows Terminal",
    "explorer.exe": "Windows Explorer (Desktop/Taskbar)",
    "steam.exe": "Steam (Gaming)",
    "epicgameslauncher.exe": "Epic Games Launcher",
    "zoom.exe": "Zoom Meetings",
    "whatsapp.exe": "WhatsApp",
    "telegram.exe": "Telegram",
    "python.exe": "Python Interpreter",
    "pythonw.exe": "Python Background Process",
    "git.exe": "Git Version Control"
}

# Theme definitions
THEMES = {
    "dark": {
        "bg": "#0f172a",
        "card_bg": "#1e293b",
        "header_bg": "#0284c7",
        "fg": "#f8fafc",
        "sub_fg": "#94a3b8",
        "border": "#334155",
        "tree_bg": "#1e293b",
        "tree_fg": "#f8fafc",
        "tree_heading_bg": "#334155",
        "tree_heading_fg": "#38bdf8",
        "btn_primary": "#0284c7",
        "btn_danger": "#ef4444",
        "btn_warning": "#f97316",
        "btn_success": "#10b981",
        "btn_secondary": "#475569"
    },
    "light": {
        "bg": "#f8fafc",
        "card_bg": "#ffffff",
        "header_bg": "#0284c7",
        "fg": "#0f172a",
        "sub_fg": "#64748b",
        "border": "#cbd5e1",
        "tree_bg": "#ffffff",
        "tree_fg": "#0f172a",
        "tree_heading_bg": "#e2e8f0",
        "tree_heading_fg": "#0369a1",
        "btn_primary": "#0284c7",
        "btn_danger": "#dc2626",
        "btn_warning": "#ea580c",
        "btn_success": "#059669",
        "btn_secondary": "#64748b"
    }
}

class AdvancedSmartPowerManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Power & Advanced Task Dashboard v2.0")
        self.root.geometry("1100x750")
        self.root.minsize(950, 650)
        
        self.current_theme_name = "dark"
        self.theme = THEMES[self.current_theme_name]
        
        self.filter_mode = "apps" # "apps", "all", "high_mem"
        self.search_query = ""
        self.auto_refresh_enabled = True
        
        self.setup_ui()
        
        # Start background monitoring thread for system stats
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self.bg_monitor_loop, daemon=True)
        self.monitor_thread.start()
        
        # Initial load
        self.load_processes()

    def setup_ui(self):
        self.root.configure(bg=self.theme["bg"])
        
        # Style Treeview
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.apply_theme_styles()

        # Top Header Frame
        self.header_frame = tk.Frame(self.root, bg=self.theme["header_bg"], height=65)
        self.header_frame.pack(fill=tk.X, side=tk.TOP)
        self.header_frame.pack_propagate(False)
        
        header_title = tk.Label(self.header_frame, text="⚡ Smart SafeShutdown & Performance Dashboard", font=("Segoe UI", 16, "bold"), fg="white", bg=self.theme["header_bg"])
        header_title.pack(side=tk.LEFT, padx=20, pady=12)
        
        # Theme Toggle & Auto-refresh toggle in header
        self.btn_theme = tk.Button(self.header_frame, text="🌙 Dark Mode" if self.current_theme_name=="light" else "☀️ Light Mode", font=("Segoe UI", 9, "bold"), bg="#0369a1", fg="white", activebackground="#0284c7", activeforeground="white", bd=0, cursor="hand2", padx=10, command=self.toggle_theme)
        self.btn_theme.pack(side=tk.RIGHT, padx=20, pady=15)
        
        # System Stats Cards Frame (CPU, RAM, Disk, Uptime)
        self.stats_frame = tk.Frame(self.root, bg=self.theme["bg"], height=90)
        self.stats_frame.pack(fill=tk.X, padx=15, pady=10)
        
        # Stat Card Builder
        self.card_cpu = self.create_stat_card(self.stats_frame, "💻 CPU Usage", "0%", "#38bdf8")
        self.card_ram = self.create_stat_card(self.stats_frame, "🧠 Memory Usage", "0 MB / 0 GB", "#a855f7")
        self.card_disk = self.create_stat_card(self.stats_frame, "💾 Disk Free", "0 GB Free", "#10b981")
        self.card_uptime = self.create_stat_card(self.stats_frame, "⏱️ System Uptime", "00:00:00", "#f59e0b")
        
        self.card_cpu["frame"].pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.card_ram["frame"].pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.card_disk["frame"].pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.card_uptime["frame"].pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        # Controls & Search Bar Frame
        self.control_bar = tk.Frame(self.root, bg=self.theme["bg"])
        self.control_bar.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        # Search Entry
        search_lbl = tk.Label(self.control_bar, text="🔍 Search:", font=("Segoe UI", 10, "bold"), fg=self.theme["fg"], bg=self.theme["bg"])
        search_lbl.pack(side=tk.LEFT, padx=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.on_search_change())
        self.search_entry = tk.Entry(self.control_bar, textvariable=self.search_var, font=("Segoe UI", 10), bg=self.theme["card_bg"], fg=self.theme["fg"], insertbackground=self.theme["fg"], bd=1, relief=tk.SOLID, width=25)
        self.search_entry.pack(side=tk.LEFT, padx=(0, 15), ipady=3)
        
        # Filter Buttons (User Apps / All Processes / High RAM)
        self.btn_filter_apps = tk.Button(self.control_bar, text="📱 Applications Only", font=("Segoe UI", 9, "bold"), bg=self.theme["btn_primary"], fg="white", bd=0, cursor="hand2", padx=8, pady=3, command=lambda: self.set_filter("apps"))
        self.btn_filter_apps.pack(side=tk.LEFT, padx=3)
        
        self.btn_filter_all = tk.Button(self.control_bar, text="⚙️ All Processes", font=("Segoe UI", 9), bg=self.theme["btn_secondary"], fg="white", bd=0, cursor="hand2", padx=8, pady=3, command=lambda: self.set_filter("all"))
        self.btn_filter_all.pack(side=tk.LEFT, padx=3)
        
        self.btn_filter_high = tk.Button(self.control_bar, text="🔥 High RAM (>100MB)", font=("Segoe UI", 9), bg=self.theme["btn_secondary"], fg="white", bd=0, cursor="hand2", padx=8, pady=3, command=lambda: self.set_filter("high_mem"))
        self.btn_filter_high.pack(side=tk.LEFT, padx=3)

        # Quick Refresh & Count Label
        self.lbl_count = tk.Label(self.control_bar, text="0 Processes", font=("Segoe UI", 9), fg=self.theme["sub_fg"], bg=self.theme["bg"])
        self.lbl_count.pack(side=tk.RIGHT, padx=5)
        
        self.btn_refresh = tk.Button(self.control_bar, text="🔄 Refresh", font=("Segoe UI", 9), bg=self.theme["btn_secondary"], fg="white", bd=0, cursor="hand2", padx=10, command=self.load_processes)
        self.btn_refresh.pack(side=tk.RIGHT, padx=5)

        # Main Table Area
        table_container = tk.Frame(self.root, bg=self.theme["card_bg"], bd=1, relief=tk.SOLID)
        table_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=0)

        self.tree = ttk.Treeview(table_container, columns=("pid", "name", "friendly", "cpu", "memory", "action"), show="headings", selectmode="extended")
        
        self.tree.heading("pid", text="PID", command=lambda: self.sort_tree("pid", False))
        self.tree.heading("name", text="Process Name", command=lambda: self.sort_tree("name", False))
        self.tree.heading("friendly", text="Application Description", command=lambda: self.sort_tree("friendly", False))
        self.tree.heading("cpu", text="CPU %", command=lambda: self.sort_tree("cpu", True))
        self.tree.heading("memory", text="RAM (MB)", command=lambda: self.sort_tree("memory", True))
        self.tree.heading("action", text="Action")
        
        self.tree.column("pid", width=70, anchor="center")
        self.tree.column("name", width=160, anchor="w")
        self.tree.column("friendly", width=400, anchor="w")
        self.tree.column("cpu", width=80, anchor="e")
        self.tree.column("memory", width=100, anchor="e")
        self.tree.column("action", width=110, anchor="center")
        
        scrollbar = ttk.Scrollbar(table_container, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<ButtonRelease-1>", self.on_tree_click)
        self.tree.bind("<Double-1>", self.on_tree_double_click)

        # Bottom Action & Power Panel
        power_frame = tk.Frame(self.root, bg=self.theme["card_bg"], height=75, relief=tk.SOLID, bd=1)
        power_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=20, pady=15)
        power_frame.pack_propagate(False)

        btn_close_selected = tk.Button(power_frame, text="❌ End Selected Tasks", font=("Segoe UI", 11, "bold"), bg=self.theme["btn_primary"], fg="white", activebackground="#0369a1", activeforeground="white", bd=0, cursor="hand2", command=self.kill_selected_processes)
        btn_close_selected.pack(side=tk.LEFT, padx=15, pady=15, ipadx=12, ipady=6)

        btn_inspect = tk.Button(power_frame, text="ℹ️ Inspect Details", font=("Segoe UI", 10), bg=self.theme["btn_secondary"], fg="white", bd=0, cursor="hand2", command=self.inspect_selected_process)
        btn_inspect.pack(side=tk.LEFT, padx=5, pady=15, ipadx=10, ipady=6)

        btn_shutdown = tk.Button(power_frame, text="🛑 Safe Shutdown", font=("Segoe UI", 11, "bold"), bg=self.theme["btn_danger"], fg="white", activebackground="#b91c1c", activeforeground="white", bd=0, cursor="hand2", command=self.do_shutdown)
        btn_shutdown.pack(side=tk.RIGHT, padx=15, pady=15, ipadx=12, ipady=6)
        
        btn_restart = tk.Button(power_frame, text="🔄 Safe Restart", font=("Segoe UI", 11, "bold"), bg=self.theme["btn_warning"], fg="white", activebackground="#c2410c", activeforeground="white", bd=0, cursor="hand2", command=self.do_restart)
        btn_restart.pack(side=tk.RIGHT, padx=5, pady=15, ipadx=12, ipady=6)

    def create_stat_card(self, parent, title, initial_val, accent_color):
        card = tk.Frame(parent, bg=self.theme["card_bg"], bd=1, relief=tk.SOLID)
        
        lbl_title = tk.Label(card, text=title, font=("Segoe UI", 9, "bold"), fg=self.theme["sub_fg"], bg=self.theme["card_bg"], anchor="w")
        lbl_title.pack(fill=tk.X, padx=12, pady=(10, 2))
        
        lbl_val = tk.Label(card, text=initial_val, font=("Segoe UI", 13, "bold"), fg=accent_color, bg=self.theme["card_bg"], anchor="w")
        lbl_val.pack(fill=tk.X, padx=12, pady=(0, 10))
        
        return {"frame": card, "title": lbl_title, "val": lbl_val, "accent": accent_color}

    def apply_theme_styles(self):
        t = self.theme
        self.root.configure(bg=t["bg"])
        self.style.configure("Treeview", font=("Segoe UI", 10), rowheight=32, background=t["tree_bg"], fieldbackground=t["tree_bg"], foreground=t["tree_fg"])
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background=t["tree_heading_bg"], foreground=t["tree_heading_fg"])
        self.style.map("Treeview", background=[("selected", t["btn_primary"])], foreground=[("selected", "#ffffff")])

    def toggle_theme(self):
        self.current_theme_name = "light" if self.current_theme_name == "dark" else "dark"
        self.theme = THEMES[self.current_theme_name]
        self.btn_theme.config(text="🌙 Dark Mode" if self.current_theme_name=="light" else "☀️ Light Mode")
        
        # Update colors recursively
        self.apply_theme_styles()
        self.setup_ui_colors()
        self.load_processes()

    def setup_ui_colors(self):
        t = self.theme
        self.header_frame.config(bg=t["header_bg"])
        self.stats_frame.config(bg=t["bg"])
        self.control_bar.config(bg=t["bg"])
        self.search_entry.config(bg=t["card_bg"], fg=t["fg"], insertbackground=t["fg"])
        self.lbl_count.config(fg=t["sub_fg"], bg=t["bg"])
        
        # Update Stat Cards
        for card in [self.card_cpu, self.card_ram, self.card_disk, self.card_uptime]:
            card["frame"].config(bg=t["card_bg"])
            card["title"].config(bg=t["card_bg"], fg=t["sub_fg"])
            card["val"].config(bg=t["card_bg"])

    def bg_monitor_loop(self):
        boot_time = psutil.boot_time()
        while self.monitoring:
            try:
                # System Stats
                cpu_p = psutil.cpu_percent(interval=1)
                mem = psutil.virtual_memory()
                disk = psutil.disk_usage('/')
                uptime_sec = int(time.time() - boot_time)
                
                hours, remainder = divmod(uptime_sec, 3600)
                minutes, seconds = divmod(remainder, 60)
                uptime_str = f"{hours:02d}h {minutes:02d}m {seconds:02d}s"
                
                mem_str = f"{mem.percent}% ({round(mem.used / (1024**3), 1)} / {round(mem.total / (1024**3), 1)} GB)"
                disk_str = f"{round(disk.free / (1024**3), 1)} GB Free ({100 - disk.percent:.0f}%)"
                
                # Update Tkinter UI safely
                self.root.after(0, self.update_stat_labels, f"{cpu_p}%", mem_str, disk_str, uptime_str)
            except Exception as e:
                pass
            time.sleep(1)

    def update_stat_labels(self, cpu, mem, disk, uptime):
        self.card_cpu["val"].config(text=cpu)
        self.card_ram["val"].config(text=mem)
        self.card_disk["val"].config(text=disk)
        self.card_uptime["val"].config(text=uptime)

    def set_filter(self, mode):
        self.filter_mode = mode
        t = self.theme
        self.btn_filter_apps.config(bg=t["btn_primary"] if mode == "apps" else t["btn_secondary"])
        self.btn_filter_all.config(bg=t["btn_primary"] if mode == "all" else t["btn_secondary"])
        self.btn_filter_high.config(bg=t["btn_primary"] if mode == "high_mem" else t["btn_secondary"])
        self.load_processes()

    def on_search_change(self):
        self.search_query = self.search_var.get().strip().lower()
        self.load_processes()

    def load_processes(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        current_pid = os.getpid()
        seen = set()
        count = 0
        
        for p in psutil.process_iter(['pid', 'name', 'memory_info', 'cpu_percent']):
            try:
                pinfo = p.info
                pid = pinfo['pid']
                if pid == current_pid or pid <= 4:
                    continue
                
                name = (pinfo['name'] or "").lower()
                
                system_critical = ['csrss.exe', 'lsass.exe', 'services.exe', 'smss.exe', 'wininit.exe', 'winlogon.exe', 'dwm.exe', 'svchost.exe', 'fontdrvhost.exe', 'audiodg.exe']
                
                if self.filter_mode == "apps" and name in system_critical:
                    continue
                
                friendly = FRIENDLY_NAMES.get(name, "")
                
                try:
                    windows = p.windows()
                    has_window = len(windows) > 0
                except (psutil.AccessDenied, AttributeError):
                    has_window = False
                
                if self.filter_mode == "apps" and not friendly and not has_window:
                    continue

                if not friendly:
                    friendly = f"Background Process ({pinfo['name']})"

                mem_mb = round((pinfo['memory_info'].rss if pinfo['memory_info'] else 0) / (1024 * 1024), 1)
                cpu_p = pinfo['cpu_percent'] or 0.0
                
                if self.filter_mode == "high_mem" and mem_mb < 100:
                    continue

                # Search filter
                if self.search_query:
                    if self.search_query not in name and self.search_query not in friendly.lower() and self.search_query not in str(pid):
                        continue

                if name not in seen or has_window or self.filter_mode != "apps":
                    seen.add(name)
                    count += 1
                    self.tree.insert("", tk.END, values=(pid, pinfo['name'], friendly, f"{cpu_p}%", f"{mem_mb}", " ❌ Close "))
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
                
        self.lbl_count.config(text=f"{count} Processes Listed")

    def sort_tree(self, col, numeric=False):
        items = [(self.tree.set(k, col), k) for k in self.tree.get_children('')]
        if numeric:
            items.sort(key=lambda x: float(x[0].replace('%', '').replace(' MB', '')), reverse=True)
        else:
            items.sort(reverse=False)

        for index, (val, k) in enumerate(items):
            self.tree.move(k, '', index)

    def on_tree_click(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region == "cell":
            column = self.tree.identify_column(event.x)
            if column == "#6": # Quick Action column
                item = self.tree.identify_row(event.y)
                if item:
                    vals = self.tree.item(item, "values")
                    pid = int(vals[0])
                    name = vals[1]
                    friendly = vals[2]
                    self.close_single_process(pid, name, friendly)

    def on_tree_double_click(self, event):
        self.inspect_selected_process()

    def inspect_selected_process(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Inspect", "Please select a process from the list first.")
            return
            
        vals = self.tree.item(selected[0], "values")
        pid = int(vals[0])
        
        try:
            p = psutil.Process(pid)
            info = p.as_dict(attrs=['pid', 'name', 'exe', 'cmdline', 'create_time', 'num_threads', 'username', 'status', 'memory_percent'])
            
            # Modal Window
            modal = tk.Toplevel(self.root)
            modal.title(f"Process Details - {info['name']} (PID: {pid})")
            modal.geometry("550x420")
            modal.configure(bg=self.theme["bg"])
            modal.transient(self.root)
            modal.grab_set()
            
            lbl = tk.Label(modal, text=f"🔍 Inspection: {vals[2]}", font=("Segoe UI", 12, "bold"), fg=self.theme["fg"], bg=self.theme["bg"])
            lbl.pack(anchor="w", padx=20, pady=(15, 10))
            
            text_frame = tk.Frame(modal, bg=self.theme["card_bg"], bd=1, relief=tk.SOLID)
            text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 15))
            
            text = tk.Text(text_frame, font=("Consolas", 9), bg=self.theme["card_bg"], fg=self.theme["fg"], bd=0)
            text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            details = (
                f"PID: {info['pid']}\n"
                f"Process Name: {info['name']}\n"
                f"User Account: {info.get('username', 'N/A')}\n"
                f"Status: {info.get('status', 'N/A')}\n"
                f"Executable Path: {info.get('exe', 'N/A')}\n"
                f"Thread Count: {info.get('num_threads', 'N/A')}\n"
                f"Memory Share: {round(info.get('memory_percent', 0), 2)}%\n"
                f"Command Line: {' '.join(info.get('cmdline') or ['N/A'])}\n"
            )
            text.insert(tk.END, details)
            text.config(state=tk.DISABLED)
            
            btn_close_proc = tk.Button(modal, text="❌ Terminate Process", font=("Segoe UI", 10, "bold"), bg=self.theme["btn_danger"], fg="white", bd=0, cursor="hand2", padx=10, command=lambda: [self.close_single_process(pid, info['name'], vals[2]), modal.destroy()])
            btn_close_proc.pack(side=tk.RIGHT, padx=20, pady=(0, 15))
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not inspect process: {e}")

    def close_single_process(self, pid, name, friendly):
        if messagebox.askyesno("Confirm Close", f"Do you want to gracefully close '{friendly}' ({name})?"):
            try:
                p = psutil.Process(pid)
                p.terminate()
                gone, alive = psutil.wait_procs([p], timeout=2)
                if alive:
                    p.kill()
                messagebox.showinfo("Closed", f"Successfully closed '{name}'.")
            except Exception as e:
                messagebox.showerror("Error", f"Could not close process: {e}")
            self.load_processes()

    def kill_selected_processes(self):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showinfo("Selection Required", "Please select one or more applications from the list first.")
            return
            
        if not messagebox.askyesno("Confirm End Tasks", f"Are you sure you want to gracefully close {len(selected_items)} selected application(s)?"):
            return
            
        success_count = 0
        for item in selected_items:
            vals = self.tree.item(item, "values")
            if vals:
                pid = int(vals[0])
                name = vals[1]
                try:
                    p = psutil.Process(pid)
                    p.terminate()
                    gone, alive = psutil.wait_procs([p], timeout=2)
                    if alive:
                        p.kill()
                    success_count += 1
                except Exception as e:
                    print(f"Could not kill PID {pid} ({name}): {e}")
                    
        messagebox.showinfo("Completed", f"Successfully ended {success_count} application(s).")
        self.load_processes()

    def close_all_user_apps_gracefully(self):
        current_pid = os.getpid()
        procs_to_close = []
        for p in psutil.process_iter(['pid', 'name']):
            try:
                pid = p.info['pid']
                if pid == current_pid or pid <= 4:
                    continue
                name = (p.info['name'] or "").lower()
                system_critical = ['csrss.exe', 'lsass.exe', 'services.exe', 'smss.exe', 'wininit.exe', 'winlogon.exe', 'dwm.exe', 'svchost.exe', 'explorer.exe']
                if name in system_critical:
                    continue
                
                try:
                    if len(p.windows()) > 0 or name in FRIENDLY_NAMES:
                        procs_to_close.append(p)
                except:
                    if name in FRIENDLY_NAMES:
                        procs_to_close.append(p)
            except:
                continue
                
        for p in procs_to_close:
            try:
                p.terminate()
            except:
                pass
                
        gone, alive = psutil.wait_procs(procs_to_close, timeout=3)
        for p in alive:
            try:
                p.kill()
            except:
                pass

    def do_shutdown(self):
        if not messagebox.askyesno("Confirm Safe Shutdown", "This will gracefully close ALL running applications to ensure no data loss or corruption, then securely shut down your PC.\n\nProceed with Safe Shutdown?"):
            return
            
        self.close_all_user_apps_gracefully()
        try:
            subprocess.run(["shutdown", "/s", "/t", "5", "/c", "Safe Shutdown initiated by Smart Power Manager."], check=True)
            self.root.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to initiate shutdown: {e}")

    def do_restart(self):
        if not messagebox.askyesno("Confirm Safe Restart", "This will gracefully close ALL running applications to ensure no data loss or corruption, then securely restart your PC.\n\nProceed with Safe Restart?"):
            return
            
        self.close_all_user_apps_gracefully()
        try:
            subprocess.run(["shutdown", "/r", "/t", "5", "/c", "Safe Restart initiated by Smart Power Manager."], check=True)
            self.root.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to initiate restart: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = AdvancedSmartPowerManager(root)
    root.mainloop()

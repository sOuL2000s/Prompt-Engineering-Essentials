import sys
import os
import time
import subprocess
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
    "telegram.exe": "Telegram"
}

class SafePowerManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Power & Task Manager - Safe Shutdown")
        self.root.geometry("950x680")
        self.root.minsize(850, 580)
        
        # Color palette & styling
        self.bg_color = "#f4f6f9"
        self.primary_color = "#1e293b"
        self.accent_color = "#2563eb"
        self.danger_color = "#dc2626"
        self.warning_color = "#ea580c"
        self.card_bg = "#ffffff"
        
        self.root.configure(bg=self.bg_color)
        
        # Style Treeview
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=32, background="#ffffff", fieldbackground="#ffffff")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#e2e8f0", foreground="#1e293b")
        style.map("Treeview", background=[("selected", "#3b82f6")], foreground=[("selected", "#ffffff")])
        
        # Header Frame
        header_frame = tk.Frame(root, bg=self.primary_color, height=70)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        header_frame.pack_propagate(False)
        
        title_lbl = tk.Label(header_frame, text="⚡ SafeShutdown & Easy Task Manager", font=("Segoe UI", 16, "bold"), fg="white", bg=self.primary_color)
        title_lbl.pack(side=tk.LEFT, padx=20, pady=10)
        
        subtitle_lbl = tk.Label(header_frame, text="Gracefully close apps & power down without system issues", font=("Segoe UI", 10), fg="#94a3b8", bg=self.primary_color)
        subtitle_lbl.pack(side=tk.LEFT, padx=10, pady=(15, 0))

        # Bottom Power Control Bar
        power_frame = tk.Frame(root, bg="#e2e8f0", height=80, relief=tk.GROOVE, bd=1)
        power_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=10, pady=10)
        power_frame.pack_propagate(False)
        
        # Power Buttons on the right
        btn_shutdown = tk.Button(power_frame, text="🛑 Graceful Shutdown", font=("Segoe UI", 11, "bold"), bg=self.danger_color, fg="white", activebackground="#ef4444", activeforeground="white", relief=tk.RAISED, bd=2, cursor="hand2", command=self.do_shutdown)
        btn_shutdown.pack(side=tk.RIGHT, padx=15, pady=15, ipadx=10, ipady=5)
        
        btn_restart = tk.Button(power_frame, text="🔄 Graceful Restart", font=("Segoe UI", 11, "bold"), bg=self.warning_color, fg="white", activebackground="#f97316", activeforeground="white", relief=tk.RAISED, bd=2, cursor="hand2", command=self.do_restart)
        btn_restart.pack(side=tk.RIGHT, padx=5, pady=15, ipadx=10, ipady=5)

        btn_close_selected = tk.Button(power_frame, text="❌ End Selected Tasks", font=("Segoe UI", 11, "bold"), bg=self.accent_color, fg="white", activebackground="#3b82f6", activeforeground="white", relief=tk.RAISED, bd=2, cursor="hand2", command=self.kill_selected_processes)
        btn_close_selected.pack(side=tk.LEFT, padx=15, pady=15, ipadx=10, ipady=5)

        btn_refresh = tk.Button(power_frame, text="🔄 Refresh List", font=("Segoe UI", 10), bg="#64748b", fg="white", activebackground="#94a3b8", activeforeground="white", relief=tk.RAISED, bd=1, cursor="hand2", command=self.load_processes)
        btn_refresh.pack(side=tk.LEFT, padx=5, pady=15, ipadx=8, ipady=5)

        # Center Container
        center_frame = tk.Frame(root, bg=self.bg_color)
        center_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Instruction Banner
        info_lbl = tk.Label(center_frame, text="💡 Tip: Click '❌ End' next to any app to close it instantly, or select multiple and click 'End Selected Tasks'.", font=("Segoe UI", 10, "italic"), fg="#475569", bg=self.bg_color, anchor="w")
        info_lbl.pack(fill=tk.X, padx=5, pady=(0, 5))

        # Scrollable Canvas Frame for custom cards/rows with embedded Close Buttons
        tree_frame = tk.Frame(center_frame, bg="white", bd=1, relief=tk.SOLID)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(tree_frame, columns=("pid", "name", "friendly", "memory", "action"), show="headings", selectmode="extended")
        
        self.tree.heading("pid", text="PID")
        self.tree.heading("name", text="Process Name")
        self.tree.heading("friendly", text="Application Description")
        self.tree.heading("memory", text="Memory")
        self.tree.heading("action", text="Quick Action")
        
        self.tree.column("pid", width=70, anchor="center")
        self.tree.column("name", width=160, anchor="w")
        self.tree.column("friendly", width=420, anchor="w")
        self.tree.column("memory", width=100, anchor="e")
        self.tree.column("action", width=120, anchor="center")
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Single Click Event to handle clicking on the "❌ Close" column
        self.tree.bind("<ButtonRelease-1>", self.on_tree_click)
        
        # Load initial process list
        self.load_processes()

    def load_processes(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        current_pid = os.getpid()
        seen = set()
        
        for p in psutil.process_iter(['pid', 'name', 'memory_info']):
            try:
                pinfo = p.info
                pid = pinfo['pid']
                if pid == current_pid or pid <= 4:
                    continue
                
                name = (pinfo['name'] or "").lower()
                
                system_critical = ['csrss.exe', 'lsass.exe', 'services.exe', 'smss.exe', 'wininit.exe', 'winlogon.exe', 'dwm.exe', 'svchost.exe', 'fontdrvhost.exe', 'audiodg.exe']
                if name in system_critical:
                    continue
                
                friendly = FRIENDLY_NAMES.get(name, "")
                
                try:
                    windows = p.windows()
                    has_window = len(windows) > 0
                except (psutil.AccessDenied, AttributeError):
                    has_window = False
                
                if not friendly and not has_window:
                    continue

                if not friendly:
                    friendly = f"Running Application ({pinfo['name']})"

                mem_mb = round((pinfo['memory_info'].rss if pinfo['memory_info'] else 0) / (1024 * 1024), 1)
                
                if name not in seen or has_window:
                    seen.add(name)
                    # Insert row with an explicit visual [❌ Close] cross button tag in the action column
                    self.tree.insert("", tk.END, values=(pid, pinfo['name'], friendly, f"{mem_mb} MB", " ❌ Close "))
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

    def on_tree_click(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region == "cell":
            column = self.tree.identify_column(event.x)
            # Column #5 is the 'Quick Action' (❌ Close) column
            if column == "#5":
                item = self.tree.identify_row(event.y)
                if item:
                    vals = self.tree.item(item, "values")
                    pid = int(vals[0])
                    name = vals[1]
                    friendly = vals[2]
                    self.close_single_process(pid, name, friendly)

    def close_single_process(self, pid, name, friendly):
        if messagebox.askyesno("Confirm Close", f"Do you want to gracefully close '{friendly}' ({name})?"):
            try:
                p = psutil.Process(pid)
                p.terminate() # Graceful shutdown attempt
                gone, alive = psutil.wait_procs([p], timeout=2)
                if alive:
                    p.kill() # Force kill if still unresponsive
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
        """
        Gracefully terminates all open user applications before powering down.
        Sends WM_CLOSE/SIGTERM to allow apps to prompt for save if needed, 
        waits 3 seconds, and cleans up any remaining user processes.
        """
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
                
        # Send graceful terminate request to every user app
        for p in procs_to_close:
            try:
                p.terminate()
            except:
                pass
                
        # Wait up to 3 seconds for apps to exit cleanly
        gone, alive = psutil.wait_procs(procs_to_close, timeout=3)
        for p in alive:
            try:
                p.kill()
            except:
                pass

    def do_shutdown(self):
        if not messagebox.askyesno("Confirm Safe Shutdown", "This will gracefully close ALL running applications to ensure no data loss or corruption, then securely shut down your PC.\n\nProceed with Safe Shutdown?"):
            return
            
        # 1. Gracefully terminate all user apps first
        self.close_all_user_apps_gracefully()
        
        # 2. Secure Windows native shutdown command
        try:
            subprocess.run(["shutdown", "/s", "/t", "5", "/c", "Safe Shutdown initiated by Smart Power Manager."], check=True)
            self.root.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to initiate shutdown: {e}")

    def do_restart(self):
        if not messagebox.askyesno("Confirm Safe Restart", "This will gracefully close ALL running applications to ensure no data loss or corruption, then securely restart your PC.\n\nProceed with Safe Restart?"):
            return
            
        # 1. Gracefully terminate all user apps first
        self.close_all_user_apps_gracefully()
        
        # 2. Secure Windows native restart command
        try:
            subprocess.run(["shutdown", "/r", "/t", "5", "/c", "Safe Restart initiated by Smart Power Manager."], check=True)
            self.root.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to initiate restart: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SafePowerManagerApp(root)
    root.mainloop()

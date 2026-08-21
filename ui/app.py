import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
from pathlib import Path
import time

from core.organizer import organize_files
from core.history import HistoryManager
from core.watcher import Watcher
from core.config import load_categories, save_categories

class RuleEditorDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Edit Organization Rules")
        self.geometry("500x350")
        self.categories = load_categories()
        
        # UI Layout
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left side: Categories list
        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        ttk.Label(left_frame, text="Categories:").pack(anchor=tk.W)
        self.listbox = tk.Listbox(left_frame, width=20)
        self.listbox.pack(fill=tk.Y, expand=True)
        self.listbox.bind('<<ListboxSelect>>', self.on_select)
        
        # Right side: Extensions editor
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        ttk.Label(right_frame, text="Extensions (comma separated, e.g., .jpg, .png):").pack(anchor=tk.W)
        self.ext_text = tk.Text(right_frame, height=10, width=30)
        self.ext_text.pack(fill=tk.BOTH, expand=True, pady=(5, 10))
        
        btn_frame = ttk.Frame(right_frame)
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Save", command=self.save_rules).pack(side=tk.RIGHT)
        
        self.populate_list()
        
    def populate_list(self):
        self.listbox.delete(0, tk.END)
        for cat in self.categories:
            self.listbox.insert(tk.END, cat)
            
    def on_select(self, event):
        selection = self.listbox.curselection()
        if not selection:
            return
        cat = self.listbox.get(selection[0])
        exts = self.categories.get(cat, [])
        self.ext_text.delete("1.0", tk.END)
        self.ext_text.insert(tk.END, ", ".join(exts))
        
    def save_rules(self):
        selection = self.listbox.curselection()
        if selection:
            cat = self.listbox.get(selection[0])
            ext_str = self.ext_text.get("1.0", tk.END).strip()
            # Normalize extensions
            exts = [e.strip() if e.strip().startswith('.') else f".{e.strip()}" for e in ext_str.split(",") if e.strip()]
            self.categories[cat] = exts
            save_categories(self.categories)
            messagebox.showinfo("Saved", f"Updated rules for '{cat}'")
        self.destroy()

class DesktopOrganizerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Desktop File Organizer")
        self.geometry("700x550")
        
        self.history_manager = HistoryManager()
        self.target_dir_var = tk.StringVar(value=str(Path.home() / "Desktop"))
        self.mode_var = tk.StringVar(value="extension")
        self.watch_var = tk.BooleanVar(value=False)
        self.watcher = None
        
        self.build_ui()
        
    def log_message(self, message):
        self.log_text.config(state=tk.NORMAL)
        timestamp = time.strftime("[%H:%M:%S] ")
        self.log_text.insert(tk.END, timestamp + message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def build_ui(self):
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # --- Directory Picker ---
        dir_frame = ttk.LabelFrame(main_frame, text="Target Directory", padding=5)
        dir_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Entry(dir_frame, textvariable=self.target_dir_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(dir_frame, text="Browse", command=self.browse_dir).pack(side=tk.RIGHT)
        
        # --- Organization Modes ---
        mode_frame = ttk.LabelFrame(main_frame, text="Organization Mode", padding=5)
        mode_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Radiobutton(mode_frame, text="By Extension", variable=self.mode_var, value="extension", command=self.update_watcher_mode).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(mode_frame, text="By Date", variable=self.mode_var, value="date", command=self.update_watcher_mode).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(mode_frame, text="By Size", variable=self.mode_var, value="size", command=self.update_watcher_mode).pack(side=tk.LEFT, padx=10)
        ttk.Button(mode_frame, text="Edit Extension Rules...", command=self.open_rule_editor).pack(side=tk.RIGHT)
        
        # --- Actions ---
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(action_frame, text="Preview / Dry Run", command=lambda: self.run_organizer(dry_run=True)).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(action_frame, text="Organize Now", command=lambda: self.run_organizer(dry_run=False)).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(action_frame, text="Undo Last Run", command=self.undo_last_run).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Checkbutton(action_frame, text="Auto-Watch (Background)", variable=self.watch_var, command=self.toggle_watch).pack(side=tk.RIGHT)
        
        # --- Progress Bar ---
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, pady=(0, 10))
        
        # --- Activity Log ---
        log_frame = ttk.LabelFrame(main_frame, text="Activity Log", padding=5)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = tk.Text(log_frame, state=tk.DISABLED, wrap=tk.WORD, font=("Consolas", 9))
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)
        
        # --- Signature ---
        signature = ttk.Label(main_frame, text="Made by dhwplt", font=("Arial", 8, "italic"), foreground="gray")
        signature.pack(side=tk.BOTTOM, anchor=tk.SE, pady=(5, 0))
        
        self.log_message("Application started. Ready to organize.")
        
    def browse_dir(self):
        d = filedialog.askdirectory(initialdir=self.target_dir_var.get())
        if d:
            self.target_dir_var.set(d)
            if self.watch_var.get():
                self.log_message("Directory changed. Please toggle Auto-Watch off and on to update.")

    def open_rule_editor(self):
        RuleEditorDialog(self)
        
    def update_watcher_mode(self):
        if self.watcher and self.watcher.running:
            self.watcher.set_mode(self.mode_var.get())
            self.log_message(f"Auto-watch mode updated to '{self.mode_var.get()}'.")

    def run_organizer(self, dry_run=False):
        target = self.target_dir_var.get()
        mode = self.mode_var.get()
        
        self.progress.start(10)
        self.log_message(f"Starting {'dry run' if dry_run else 'organization'} on {target} (Mode: {mode})")
        
        def task():
            logs, moves = organize_files(target, mode, dry_run=dry_run)
            
            if not dry_run and moves:
                self.history_manager.record_run(moves)
                
            # Update GUI from main thread
            self.after(0, self.finish_organize_task, logs)
            
        threading.Thread(target=task, daemon=True).start()
        
    def finish_organize_task(self, logs):
        self.progress.stop()
        for log in logs:
            self.log_message(log)
        self.log_message("Finished.")

    def undo_last_run(self):
        self.progress.start(10)
        self.log_message("Attempting to undo last run...")
        
        def task():
            logs = self.history_manager.undo_last_run()
            self.after(0, self.finish_undo_task, logs)
            
        threading.Thread(target=task, daemon=True).start()

    def finish_undo_task(self, logs):
        self.progress.stop()
        for log in logs:
            self.log_message(log)

    def toggle_watch(self):
        if self.watch_var.get():
            target = self.target_dir_var.get()
            mode = self.mode_var.get()
            self.watcher = Watcher(target, mode, self.log_message)
            self.watcher.start()
        else:
            if self.watcher:
                self.watcher.stop()
                self.watcher = None

def run_app():
    app = DesktopOrganizerApp()
    app.mainloop()

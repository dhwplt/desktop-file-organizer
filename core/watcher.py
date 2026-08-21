import time
import threading
from pathlib import Path
from .organizer import organize_files
from .history import HistoryManager

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
    HAS_WATCHDOG = True
except ImportError:
    HAS_WATCHDOG = False
    class FileSystemEventHandler:
        pass

class OrganizerHandler(FileSystemEventHandler):
    def __init__(self, target_dir, mode, logger_callback):
        self.target_dir = target_dir
        self.mode = mode
        self.logger_callback = logger_callback
        self.history_manager = HistoryManager()
        self.last_run = 0

    def on_created(self, event):
        if event.is_directory:
            return
        
        # Debounce to prevent multiple rapid runs
        current_time = time.time()
        if current_time - self.last_run < 2.0:
            return
        self.last_run = current_time
        
        # Wait a brief moment to ensure file is completely written
        time.sleep(1)
        
        logs, moves = organize_files(self.target_dir, self.mode, dry_run=False)
        if moves:
            self.history_manager.record_run(moves)
        
        for log in logs:
            if "Error" in log or "Moved:" in log:
                self.logger_callback(log)


class Watcher:
    def __init__(self, target_dir, mode, logger_callback):
        self.target_dir = target_dir
        self.mode = mode
        self.logger_callback = logger_callback
        self.observer = None
        self.running = False
        self.thread = None

    def start(self):
        if self.running:
            return
            
        self.running = True
        if HAS_WATCHDOG:
            self.observer = Observer()
            handler = OrganizerHandler(self.target_dir, self.mode, self.logger_callback)
            self.observer.schedule(handler, self.target_dir, recursive=False)
            self.observer.start()
            self.logger_callback("Started watching directory (Watchdog).")
        else:
            self.thread = threading.Thread(target=self._poll, daemon=True)
            self.thread.start()
            self.logger_callback("Started watching directory (Polling).")

    def stop(self):
        if not self.running:
            return
        self.running = False
        if self.observer:
            self.observer.stop()
            self.observer.join()
            self.observer = None
        self.logger_callback("Stopped watching directory.")

    def set_mode(self, mode):
        self.mode = mode

    def _poll(self):
        # Fallback polling mechanism
        history_manager = HistoryManager()
        while self.running:
            time.sleep(5)
            if not self.running:
                break
                
            # Only run if there are actual files in the root
            target_path = Path(self.target_dir)
            if target_path.exists():
                has_files = any(p.is_file() and not p.name.startswith('.') for p in target_path.iterdir())
                if has_files:
                    logs, moves = organize_files(self.target_dir, self.mode, dry_run=False)
                    if moves:
                        history_manager.record_run(moves)
                    for log in logs:
                        if "Error" in log or "Moved:" in log:
                            self.logger_callback(log)

import json
import shutil
from pathlib import Path

HISTORY_FILE = Path.home() / ".desktop_organizer_history.json"

class HistoryManager:
    def __init__(self):
        self.history_file = HISTORY_FILE

    def _load_history(self) -> list:
        if self.history_file.exists():
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_history(self, history: list):
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=4)

    def record_run(self, moves: list[dict]):
        """
        moves should be a list of dicts: {"src": "original_path", "dest": "new_path"}
        """
        if not moves:
            return
        
        history = self._load_history()
        history.append(moves)
        
        # Keep only the last 10 runs to avoid huge files
        if len(history) > 10:
            history = history[-10:]
            
        self._save_history(history)

    def undo_last_run(self) -> list[str]:
        """
        Undoes the last recorded run.
        Returns a list of log messages describing what happened.
        """
        history = self._load_history()
        if not history:
            return ["No history available to undo."]
        
        last_run = history.pop()
        logs = []
        
        for move in last_run:
            src = Path(move["src"])
            dest = Path(move["dest"])
            
            if dest.exists():
                try:
                    # Move back to original src
                    # Note: We should make sure the original src folder still exists just in case
                    src.parent.mkdir(parents=True, exist_ok=True)
                    
                    # Handle if the source file already exists (unlikely unless replaced)
                    actual_src = src
                    counter = 1
                    while actual_src.exists():
                        actual_src = src.with_name(f"{src.stem} ({counter}){src.suffix}")
                        counter += 1
                        
                    shutil.move(str(dest), str(actual_src))
                    logs.append(f"Undid: {dest.name} -> {actual_src.parent}")
                except Exception as e:
                    logs.append(f"Error undoing {dest.name}: {e}")
            else:
                logs.append(f"Could not find {dest} to undo.")
                
        self._save_history(history)
        logs.append("Undo completed.")
        return logs

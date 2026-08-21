import os
import shutil
import datetime
from pathlib import Path
from .config import load_categories

def get_safe_destination(dest_path: Path) -> Path:
    """Returns a safe path, appending a counter if the file already exists."""
    if not dest_path.exists():
        return dest_path
    
    counter = 1
    while True:
        new_path = dest_path.with_name(f"{dest_path.stem} ({counter}){dest_path.suffix}")
        if not new_path.exists():
            return new_path
        counter += 1

def is_ignored(path: Path) -> bool:
    """Check if the path should be ignored by the organizer."""
    if path.is_dir():
        return True
    if path.name.startswith('.'):
        return True
    if path.name.lower() in ['desktop.ini', 'thumbs.db']:
        return True
    return False

def get_category_by_extension(file_path: Path, categories: dict) -> str:
    ext = file_path.suffix.lower()
    for cat, exts in categories.items():
        if ext in exts:
            return cat
    return "Others"

def get_category_by_date(file_path: Path) -> str:
    mtime = file_path.stat().st_mtime
    dt = datetime.datetime.fromtimestamp(mtime)
    return dt.strftime("%Y-%m-%d")

def get_category_by_size(file_path: Path) -> str:
    size_bytes = file_path.stat().st_size
    mb = size_bytes / (1024 * 1024)
    if mb < 10:
        return "Small (< 10MB)"
    elif mb <= 100:
        return "Medium (10-100MB)"
    else:
        return "Large (> 100MB)"

def organize_files(target_dir: str, mode: str, dry_run: bool = False) -> tuple[list[str], list[dict]]:
    """
    Organizes files in the target directory based on the mode.
    mode can be 'extension', 'date', or 'size'.
    Returns a tuple of (logs, moves) where logs is a list of string messages,
    and moves is a list of dictionaries with 'src' and 'dest' keys.
    """
    target_path = Path(target_dir)
    if not target_path.exists() or not target_path.is_dir():
        return ["Target directory does not exist."], []

    categories = load_categories()
    logs = []
    moves = []

    for item in target_path.iterdir():
        if is_ignored(item):
            continue
            
        # Determine destination folder based on mode
        folder_name = "Others"
        if mode == "extension":
            folder_name = get_category_by_extension(item, categories)
        elif mode == "date":
            folder_name = get_category_by_date(item)
        elif mode == "size":
            folder_name = get_category_by_size(item)
            
        dest_dir = target_path / folder_name
        dest_file = dest_dir / item.name
        
        safe_dest_file = get_safe_destination(dest_file)
        
        if not dry_run:
            dest_dir.mkdir(parents=True, exist_ok=True)
            try:
                shutil.move(str(item), str(safe_dest_file))
                moves.append({"src": str(item), "dest": str(safe_dest_file)})
                logs.append(f"Moved: {item.name} -> {folder_name}/")
            except Exception as e:
                logs.append(f"Error moving {item.name}: {e}")
        else:
            logs.append(f"[Preview] Would move: {item.name} -> {folder_name}/")
            
    if not logs:
        logs.append("No files to organize.")
        
    return logs, moves

import json
from pathlib import Path

CONFIG_FILE = Path.home() / ".desktop_organizer_rules.json"

DEFAULT_CATEGORIES = {
    "Images": [".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".bmp", ".ico"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".xls", ".pptx", ".ppt", ".csv", ".rtf"],
    "Media": [".mp3", ".mp4", ".mov", ".wav", ".mkv", ".avi", ".flv", ".aac"],
    "Archives": [".zip", ".tar", ".gz", ".rar", ".7z", ".bz2"],
    "Code": [".py", ".js", ".html", ".css", ".json", ".c", ".cpp", ".java", ".xml", ".sh", ".bat"],
    "Others": [] # Catch-all
}

def load_categories() -> dict:
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return DEFAULT_CATEGORIES.copy()
    return DEFAULT_CATEGORIES.copy()

def save_categories(categories: dict):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(categories, f, indent=4)

# Desktop File Organizer

A modular, feature-rich Python application for organizing your files using Tkinter.

## Features

- **Multiple Organization Modes**: Sort files by extension categories, date (Last Modified), or file size.
- **Dry Run / Preview**: See what will be moved before actually touching the files.
- **Undo Capability**: Easily undo the last organization run and restore files to their exact previous locations.
- **Auto-Watch (Background)**: Automatically monitors your selected directory in the background and organizes newly added files in real-time.
- **Customizable Rules**: Edit category names and file extensions right from the GUI.
- **Safety First**: Prevents overwriting duplicate files by auto-incrementing file names, and ignores system/hidden folders to avoid data corruption.

## Prerequisites

- Python 3.7+
- (Optional but recommended) `watchdog` for efficient real-time background file monitoring.

## Installation

1. Clone or download the repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application with:
```bash
python main.py
```

1. **Select Target Directory**: Use the "Browse" button to choose the folder you want to organize.
2. **Choose Mode**: Select your preferred organization method (Extension, Date, or Size).
3. **Actions**: 
   - Use "Preview / Dry Run" to see the plan.
   - Use "Organize Now" to execute.
   - Toggle "Auto-Watch" for continuous background sorting.

## Architecture

- `core/`: Contains headless sorting logic, history management, configuration, and background watchers.
- `ui/`: Contains the Tkinter app components.

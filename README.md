# Smart File Organizer (Python)

A CLI tool that organizes messy folders by automatically sorting files into category folders (Images, Documents, Code, etc.).

## Features
- 10 file categories with 80+ extensions
- Dry-run preview mode
- Auto-rename on conflict
- Operation logging (JSON)
- Summary report with category breakdown

## Usage
```bash
# Preview what would happen
python organizer.py ~/Downloads --dry-run

# Actually organize
python organizer.py ~/Downloads

# Organize with log
python organizer.py ~/Downloads --log
```

## Categories
Images, Documents, Spreadsheets, Presentations, Videos, Audio, Archives, Code, Executables, Others

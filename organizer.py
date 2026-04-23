"""
Smart File Organizer
Organizes files in a directory into categorized folders.
"""
import argparse
import shutil
import sys
from pathlib import Path
from datetime import datetime
import hashlib
import json


FILE_CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".tex", ".md"},
    "Spreadsheets": {".xls", ".xlsx", ".csv", ".ods"},
    "Presentations": {".ppt", ".pptx", ".odp", ".key"},
    "Videos": {".mp4", ".avi", ".mov", ".mkv", ".flv", ".wmv", ".webm", ".m4v"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a", ".wma"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "Code": {".py", ".java", ".js", ".jsx", ".ts", ".tsx", ".cpp", ".c", ".h",
             ".html", ".css", ".php", ".rb", ".go", ".rs", ".swift", ".kt"},
    "Executables": {".exe", ".msi", ".app", ".deb", ".rpm", ".dmg"},
    "Others": set()
}


class FileOrganizer:
    def __init__(self, source_dir, dry_run=False):
        self.source = Path(source_dir).expanduser().resolve()
        self.dry_run = dry_run
        self.moves = []
        self.errors = []

        if not self.source.exists():
            raise FileNotFoundError(f"Source directory not found: {self.source}")
        if not self.source.is_dir():
            raise NotADirectoryError(f"Not a directory: {self.source}")

    def categorize(self, file_path):
        ext = file_path.suffix.lower()
        for category, extensions in FILE_CATEGORIES.items():
            if ext in extensions:
                return category
        return "Others"

    def organize(self):
        for item in self.source.iterdir():
            if item.is_dir():
                continue
            if item.name.startswith("."):
                continue
            if item.name == "organize_log.json":
                continue

            category = self.categorize(item)
            target_dir = self.source / category
            target_path = target_dir / item.name

            if target_path.exists():
                stem = item.stem
                counter = 1
                while target_path.exists():
                    target_path = target_dir / f"{stem}_{counter}{item.suffix}"
                    counter += 1

            self.moves.append({
                "file": item.name,
                "category": category,
                "destination": str(target_path.relative_to(self.source))
            })

            if not self.dry_run:
                try:
                    target_dir.mkdir(exist_ok=True)
                    shutil.move(str(item), str(target_path))
                except Exception as e:
                    self.errors.append({"file": item.name, "error": str(e)})

    def find_duplicates(self):
        hashes = {}
        duplicates = []
        for root, _, files in Path(self.source).walk() if hasattr(Path, "walk") else []:
            for name in files:
                path = Path(root) / name
                try:
                    hash_val = self._hash_file(path)
                    if hash_val in hashes:
                        duplicates.append((path, hashes[hash_val]))
                    else:
                        hashes[hash_val] = path
                except OSError:
                    continue
        return duplicates

    def _hash_file(self, path, chunk_size=8192):
        h = hashlib.md5()
        with open(path, "rb") as f:
            while chunk := f.read(chunk_size):
                h.update(chunk)
        return h.hexdigest()

    def save_log(self):
        log_path = self.source / "organize_log.json"
        log = {
            "timestamp": datetime.now().isoformat(),
            "source": str(self.source),
            "dry_run": self.dry_run,
            "moves": self.moves,
            "errors": self.errors
        }
        with open(log_path, "w") as f:
            json.dump(log, f, indent=2)
        print(f"Log saved to {log_path}")

    def print_summary(self):
        from collections import Counter
        categories = Counter(m["category"] for m in self.moves)
        print(f"\n=== Summary ===")
        print(f"Source: {self.source}")
        print(f"Total files: {len(self.moves)}")
        print(f"Errors: {len(self.errors)}")
        print(f"Mode: {'DRY RUN' if self.dry_run else 'LIVE'}")
        print("\nBy category:")
        for cat, count in categories.most_common():
            print(f"  {cat:15} {count:4} files")
        if self.errors:
            print("\nErrors:")
            for e in self.errors:
                print(f"  {e['file']}: {e['error']}")


def main():
    parser = argparse.ArgumentParser(description="Organize files by type")
    parser.add_argument("directory", help="Directory to organize")
    parser.add_argument("--dry-run", action="store_true", help="Preview without moving")
    parser.add_argument("--log", action="store_true", help="Save operation log")
    args = parser.parse_args()

    try:
        organizer = FileOrganizer(args.directory, dry_run=args.dry_run)
        organizer.organize()
        organizer.print_summary()
        if args.log:
            organizer.save_log()
    except (FileNotFoundError, NotADirectoryError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

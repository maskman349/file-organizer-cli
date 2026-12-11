from pathlib import Path
import shutil

# Dictionary mapping folder names to file extensions
FILE_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".pptx"],
    "Audio": [".mp3", ".wav", ".aac", ".flac"],
    "Videos": [".mp4", ".mkv", ".mov", ".avi"],
    "Archives": [".zip", ".rar", ".tar", ".gz"],
}


def get_category(file_extension: str) -> str:
    """Return the matching folder name for a file extension."""
    for category, extensions in FILE_CATEGORIES.items():
        if file_extension in extensions:
            return category
    return "Others"


def get_unique_destination(destination_folder: Path, filename: str) -> Path:
    """Avoid overwriting existing files by adding _1, _2, etc. if needed."""
    destination = destination_folder / filename
    if not destination.exists():
        return destination

    stem = Path(filename).stem      # e.g., "notes" from "notes.pdf"
    suffix = Path(filename).suffix  # e.g., ".pdf" from "notes.pdf"
    counter = 1

    while destination.exists():
        destination = destination_folder / f"{stem}_{counter}{suffix}"
        counter += 1

    return destination


def organize_folder(folder_path: str, dry_run: bool = True) -> None:
    """Sort files into category subfolders. Preview only if dry_run=True."""
    target = Path(folder_path)

    if not target.exists():
        print(f"Folder not found: {folder_path}")
        return

    moved_count = 0

    for item in target.iterdir():
        if item.is_file():
            category = get_category(item.suffix.lower())
            category_folder = target / category
            destination = get_unique_destination(category_folder, item.name)

            if dry_run:
                print(f"[DRY RUN] {item.name}  --->  {category}/{destination.name}")
            else:
                category_folder.mkdir(exist_ok=True)
                shutil.move(str(item), str(destination))
                print(f"[MOVED]   {item.name}  --->  {category}/{destination.name}")

            moved_count += 1

    if moved_count == 0:
        print("No loose files found to organize.")
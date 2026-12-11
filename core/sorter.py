from pathlib import Path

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


def scan_folder(folder_path: str) -> None:
    """Scan a folder and print where each file belongs."""
    target = Path(folder_path)

    if not target.exists():
        print(f"Folder not found: {folder_path}")
        return

    for item in target.iterdir():
        if item.is_file():
            extension = item.suffix.lower()
            category = get_category(extension)
            print(f"{item.name}  --->  {category}")
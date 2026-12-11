from pathlib import Path
import json
import shutil

# Built-in fallback rules if config.json is missing
DEFAULT_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".pptx"],
    "Audio": [".mp3", ".wav", ".aac", ".flac"],
    "Videos": [".mp4", ".mkv", ".mov", ".avi"],
    "Archives": [".zip", ".rar", ".tar", ".gz"],
}


def load_categories(config_path: str = "config.json") -> dict[str, list[str]]:
    """Load category rules from a JSON file, or fall back to built-in defaults."""
    path = Path(config_path)

    if not path.exists():
        if config_path != "config.json":
            print(f"Config '{config_path}' not found. Using default categories.")
        return DEFAULT_CATEGORIES

    try:
        with open(path, "r", encoding="utf-8") as file:
            custom_rules = json.load(file)
            return {
                category: [ext.lower() for ext in extensions]
                for category, extensions in custom_rules.items()
            }
    except (json.JSONDecodeError, AttributeError) as error:
        print(f"Warning: Invalid config file ({error}). Using default categories.")
        return DEFAULT_CATEGORIES


def get_category(file_extension: str, categories: dict[str, list[str]]) -> str:
    """Return the matching folder name for a file extension."""
    for category, extensions in categories.items():
        if file_extension in extensions:
            return category
    return "Others"


def get_unique_destination(destination_folder: Path, filename: str) -> Path:
    """Avoid overwriting existing files by adding _1, _2, etc. if needed."""
    destination = destination_folder / filename
    if not destination.exists():
        return destination

    stem = Path(filename).stem
    suffix = Path(filename).suffix
    counter = 1

    while destination.exists():
        destination = destination_folder / f"{stem}_{counter}{suffix}"
        counter += 1

    return destination


def organize_folder(
    folder_path: str, dry_run: bool = True, config_path: str = "config.json"
) -> None:
    """Sort files into category subfolders. Preview only if dry_run=True."""
    target = Path(folder_path)

    if not target.exists():
        print(f"Folder not found: {folder_path}")
        return

    categories = load_categories(config_path)
    moved_count = 0

    for item in target.iterdir():
        if item.is_file():
            category = get_category(item.suffix.lower(), categories)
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
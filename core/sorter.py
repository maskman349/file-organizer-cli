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


def format_size(num_bytes: int) -> str:
    """Convert raw bytes into a readable size (B, KB, MB, GB)."""
    size = float(num_bytes)
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024 or unit == "GB":
            return f"{num_bytes} B" if unit == "B" else f"{size:.2f} {unit}"
        size /= 1024
    return f"{num_bytes} B"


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
    """Sort files into category subfolders and print a summary report."""
    target = Path(folder_path)

    if not target.exists():
        print(f"Folder not found: {folder_path}")
        return

    categories = load_categories(config_path)
    moved_count = 0
    total_bytes = 0
    category_counts: dict[str, int] = {}

    for item in target.iterdir():
        if item.is_file():
            file_size = item.stat().st_size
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
            total_bytes += file_size
            category_counts[category] = category_counts.get(category, 0) + 1

    if moved_count == 0:
        print("No loose files found to organize.")
        return

    mode_label = "DRY RUN PREVIEW" if dry_run else "ORGANIZATION SUMMARY"
    print("\n" + "=" * 40)
    print(f" {mode_label}")
    print("=" * 40)
    for category, count in sorted(category_counts.items()):
        print(f"  {category:<15}: {count} file(s)")
    print("-" * 40)
    action_word = "Files to move" if dry_run else "Total files moved"
    print(f"  {action_word:<18}: {moved_count}")
    print(f"  Total data size   : {format_size(total_bytes)}")
    print("=" * 40)
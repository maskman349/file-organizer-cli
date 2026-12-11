from pathlib import Path
import hashlib
from send2trash import send2trash


def get_file_hash(file_path: Path) -> str:
    """Calculate the SHA-256 digital fingerprint of a file."""
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as file:
        # Read in 4KB chunks so large videos don't fill up RAM
        while chunk := file.read(4096):
            sha256.update(chunk)
    return sha256.hexdigest()


def find_duplicates(folder_path: str) -> dict[str, list[Path]]:
    """Scan a folder and its subfolders, returning duplicate files grouped by hash."""
    target = Path(folder_path)

    if not target.exists():
        print(f"Folder not found: {folder_path}")
        return {}

    seen_hashes: dict[str, list[Path]] = {}

    # rglob("*") searches the main folder AND all subfolders
    for item in target.rglob("*"):
        if item.is_file():
            file_hash = get_file_hash(item)
            seen_hashes.setdefault(file_hash, []).append(item)

    # Keep only hashes that appeared more than once
    return {h: paths for h, paths in seen_hashes.items() if len(paths) > 1}


def report_duplicates(folder_path: str) -> None:
    """Print a readable report of all duplicate files found."""
    duplicates = find_duplicates(folder_path)

    if not duplicates:
        print("No duplicate files found.")
        return

    print(f"Found {len(duplicates)} duplicate group(s):\n")
    for file_hash, paths in duplicates.items():
        print(f"Fingerprint: {file_hash[:12]}...")
        for path in paths:
            print(f"   - {path}")
        print()


def clean_duplicates(folder_path: str) -> None:
    """Keep the oldest copy in each duplicate group and move extras to the Recycle Bin."""
    duplicates = find_duplicates(folder_path)

    if not duplicates:
        print("No duplicate files found.")
        return

    files_to_trash: list[Path] = []
    bytes_saved = 0

    for paths in duplicates.values():
        # Sort by modification time so the oldest (original) file comes first
        sorted_paths = sorted(paths, key=lambda p: p.stat().st_mtime)
        original = sorted_paths[0]
        copies = sorted_paths[1:]

        print(f"[KEEP]        {original}")
        for copy in copies:
            print(f"[RECYCLE BIN] {copy}")
            files_to_trash.append(copy)
            bytes_saved += copy.stat().st_size
        print()

    print(f"Total files to move to Recycle Bin: {len(files_to_trash)} ({bytes_saved} bytes)")
    confirm = input("Type 'yes' to move these duplicate copies to the Recycle Bin: ").strip().lower()

    if confirm != "yes":
        print("Action cancelled. No files were moved.")
        return

    trashed_count = 0
    for file_path in files_to_trash:
        try:
            send2trash(str(file_path))
            print(f"Moved to Recycle Bin: {file_path}")
            trashed_count += 1
        except OSError as error:
            print(f"Could not move {file_path}: {error}")

    print(f"\nDone! Safely moved {trashed_count} duplicate file(s) to the Recycle Bin.")
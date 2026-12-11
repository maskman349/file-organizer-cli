from pathlib import Path
import hashlib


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
from pathlib import Path
import hashlib
from send2trash import send2trash


def format_size(num_bytes: int) -> str:
    """Convert raw bytes into a readable size (B, KB, MB, GB)."""
    size = float(num_bytes)
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024 or unit == "GB":
            return f"{num_bytes} B" if unit == "B" else f"{size:.2f} {unit}"
        size /= 1024
    return f"{num_bytes} B"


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

    # Stage 1: Group files by exact byte size (fast metadata check, no file reading)
    files_by_size: dict[int, list[Path]] = {}
    for item in target.rglob("*"):
        if item.is_file():
            try:
                file_size = item.stat().st_size
                files_by_size.setdefault(file_size, []).append(item)
            except OSError:
                # Skip locked or restricted system files
                continue

    # Stage 2: Only hash files when at least 2 files share the exact same byte size
    seen_hashes: dict[str, list[Path]] = {}
    for same_size_files in files_by_size.values():
        if len(same_size_files) < 2:
            continue

        for item in same_size_files:
            try:
                file_hash = get_file_hash(item)
                seen_hashes.setdefault(file_hash, []).append(item)
            except OSError:
                continue

    # Keep only hashes that appeared more than once
    return {h: paths for h, paths in seen_hashes.items() if len(paths) > 1}


def report_duplicates(folder_path: str) -> None:
    """Print a readable report of all duplicate files and recoverable space."""
    duplicates = find_duplicates(folder_path)

    if not duplicates:
        print("No duplicate files found.")
        return

    extra_copies = 0
    recoverable_bytes = 0

    print(f"Found {len(duplicates)} duplicate group(s):\n")
    for file_hash, paths in duplicates.items():
        print(f"Fingerprint: {file_hash[:12]}...")
        for path in paths:
            print(f"   - {path}")
        for extra in paths[1:]:
            extra_copies += 1
            recoverable_bytes += extra.stat().st_size
        print()

    print("=" * 40)
    print(" DUPLICATE SCAN SUMMARY")
    print("=" * 40)
    print(f"  Duplicate groups   : {len(duplicates)}")
    print(f"  Extra copies found : {extra_copies}")
    print(f"  Space recoverable  : {format_size(recoverable_bytes)}")
    print("=" * 40)


def clean_duplicates(folder_path: str) -> None:
    """Keep the oldest copy in each duplicate group and move extras to the Recycle Bin."""
    duplicates = find_duplicates(folder_path)

    if not duplicates:
        print("No duplicate files found.")
        return

    files_to_trash: list[Path] = []
    planned_bytes = 0

    for paths in duplicates.values():
        # Sort by modification time so the oldest (original) file comes first
        sorted_paths = sorted(paths, key=lambda p: p.stat().st_mtime)
        original = sorted_paths[0]
        copies = sorted_paths[1:]

        print(f"[KEEP]        {original}")
        for copy in copies:
            print(f"[RECYCLE BIN] {copy}")
            files_to_trash.append(copy)
            planned_bytes += copy.stat().st_size
        print()

    print(
        f"Total files to move to Recycle Bin: {len(files_to_trash)} "
        f"({format_size(planned_bytes)})"
    )
    confirm = (
        input("Type 'yes' to move these duplicate copies to the Recycle Bin: ")
        .strip()
        .lower()
    )

    if confirm != "yes":
        print("Action cancelled. No files were moved.")
        return

    trashed_count = 0
    recovered_bytes = 0

    for file_path in files_to_trash:
        try:
            file_size = file_path.stat().st_size
            send2trash(str(file_path))
            print(f"Moved to Recycle Bin: {file_path}")
            trashed_count += 1
            recovered_bytes += file_size
        except OSError as error:
            print(f"Could not move {file_path}: {error}")

    print("\n" + "=" * 40)
    print(" CLEANUP SUMMARY REPORT")
    print("=" * 40)
    print(f"  Original files kept : {len(duplicates)}")
    print(f"  Duplicates removed  : {trashed_count}")
    print(f"  Space recovered     : {format_size(recovered_bytes)}")
    print("=" * 40)
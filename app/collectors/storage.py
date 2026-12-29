import os
import hashlib
from collections import defaultdict
from pathlib import Path


def calculate_file_hash(file_path: Path) -> str:
    """Calculate SHA-256 hash using chunks."""
    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        while chunk := file.read(1024 * 1024):
            sha256.update(chunk)
    return sha256.hexdigest()


def find_large_files(directory: Path, min_size_mb: int):
    size_in_bytes = min_size_mb * 1024 * 1024

    larger_files = defaultdict(list)
    for file_path in directory.rglob("*"):
        try:
            if not file_path.is_file():
                continue
            if file_path.is_symlink():
                continue
            current_file_size = file_path.stat().st_size
            if current_file_size >= size_in_bytes:
                print(f"Found: {file_path}")
                larger_files[current_file_size].append(file_path)
        except OSError:
            continue
    return larger_files


def find_duplicate_files(directory: str):

    size_groups = defaultdict(list)
    # Stage 1: Group files by size
    for root, dirs, files in os.walk(directory):
        for filename in files:
            file_path = Path(root) / filename
            try:
                if file_path.is_symlink():
                    continue
                size = file_path.stat().st_size
                size_groups[size].append(file_path)

            except OSError:
                continue

    # Stage 2: Hash only files with matching sizes
    hash_groups = defaultdict(list)

    for size, paths in size_groups.items():

        if len(paths) < 2:
            continue
        for path in paths:
            try:
                file_hash = calculate_file_hash(path)
                hash_groups[file_hash].append(path)
            except OSError:
                continue

    # Return duplicate groups
    return [paths for paths in hash_groups.values() if len(paths) > 1]

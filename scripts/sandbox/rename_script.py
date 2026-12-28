#! /usr/bin/env python

'''
A simple script to rename files and folders in a directory to snake_case, remove unwanted characters, and optionally delete empty directories.
'''

import re
from pathlib import Path


def to_snake_case(text: str) -> str:
    # Split camelCase or PascalCase boundaries (e.g., "CostAnalysis" -> "Cost_Analysis")
    s1 = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", text)
    # Split acronyms followed by capitalized words (e.g., "APIResponse" -> "API_Response")
    s2 = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", s1)
    # Replace anything outside ASCII letters, digits, and underscores with "_"
    s3 = re.sub(r"[^A-Za-z0-9_]+", "_", s2)
    # Collapse repeated underscores, strip edges, and force lowercase
    cleaned = re.sub(r"_+", "_", s3).strip("_").lower()
    # Final guard to ensure only [a-z0-9_] remain
    return re.sub(r"[^a-z0-9_]", "", cleaned)


def _rename_entry(entry: Path, new_name: str, dry_run: bool) -> Path:
    new_path = entry.with_name(new_name)

    if new_path == entry:
        return entry

    if new_path.exists():
        print(f"Conflict skipped: '{entry}' -> '{new_name}' (target already exists)")
        return entry

    if dry_run:
        print(f"[DRY RUN] Rename '{entry}' -> '{new_name}'")
        return entry

    entry.rename(new_path)
    print(f"Renamed: '{entry}' -> '{new_name}'")
    return new_path


def _is_dir_empty(folder: Path) -> bool:
    return not any(folder.iterdir())


def rename_and_clean_empty_dirs(
    directory: str | Path,
    dry_run: bool = True,
    recursive: bool = True,
    rename_dirs: bool = True,
    delete_empty_dirs: bool = True,
) -> None:
    target_dir = Path(directory).resolve()

    if not target_dir.is_dir():
        raise NotADirectoryError(f"Directory does not exist: {target_dir}")

    entries = list(target_dir.rglob("*") if recursive else target_dir.iterdir())
    # Deepest paths first so children and nested folders are processed before parents
    sorted_entries = sorted(entries, key=lambda p: len(p.parts), reverse=True)

    # Pass 1: Rename files
    for entry in sorted_entries:
        if not entry.is_file():
            continue

        rel_parts = entry.relative_to(target_dir).parts
        if any(part.startswith(".") for part in rel_parts):
            continue

        stem_snake = to_snake_case(entry.stem)
        suffix_clean = re.sub(r"[^a-z0-9.]", "", entry.suffix.lower())

        if not stem_snake:
            print(f"Skipping '{entry}': stem became empty after sanitization.")
            continue

        _rename_entry(entry, f"{stem_snake}{suffix_clean}", dry_run=dry_run)

    # Pass 2: Rename matching subfolders bottom-up, then remove empty ones
    if rename_dirs or delete_empty_dirs:
        dirs_bottom_up = [
            p for p in sorted_entries if p.is_dir() and p != target_dir
        ]

        for folder in dirs_bottom_up:
            rel_parts = folder.relative_to(target_dir).parts
            if any(part.startswith(".") for part in rel_parts):
                continue

            current_folder = folder

            if rename_dirs:
                dir_snake = to_snake_case(current_folder.name)
                if dir_snake:
                    current_folder = _rename_entry(current_folder, dir_snake, dry_run=dry_run)
                else:
                    print(f"Skipping folder '{current_folder}': name became empty.")

            if delete_empty_dirs and current_folder.exists() and _is_dir_empty(current_folder):
                if dry_run:
                    print(f"[DRY RUN] Delete empty folder '{current_folder}'")
                else:
                    current_folder.rmdir()
                    print(f"Deleted empty folder: '{current_folder}'")


if __name__ == "__main__":
    script_dir = Path(__file__).resolve().parent
    # Set dry_run=False once you verify the printed output
    rename_and_clean_empty_dirs(
        script_dir,
        dry_run=False,
        recursive=True,
        rename_dirs=True,
        delete_empty_dirs=True,
    )

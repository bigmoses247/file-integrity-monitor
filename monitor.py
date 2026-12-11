import hashlib
import os
import json
import argparse


def hash_file(path):
    """Return the SHA-256 hash of a file's contents."""
    sha256 = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def scan_folder(folder):
    """Return a dict mapping relative file path -> hash, for every file in folder."""
    snapshot = {}
    for root, _, files in os.walk(folder):
        for name in files:
            full_path = os.path.join(root, name)
            rel_path = os.path.relpath(full_path, folder)
            snapshot[rel_path] = hash_file(full_path)
    return snapshot


if __name__ == "__main__":
    result = scan_folder("watched_folder")
    for path, h in result.items():
        print(f"{path}: {h}")

import json

def save_baseline(snapshot, path="baseline.json"):
    with open(path, "w") as f:
        json.dump(snapshot, f, indent=2)


def load_baseline(path="baseline.json"):
    with open(path) as f:
        return json.load(f)

def compare(old, new):
    old_files = set(old.keys())
    new_files = set(new.keys())

    added = new_files - old_files
    removed = old_files - new_files
    common = old_files & new_files
    modified = {f for f in common if old[f] != new[f]}

    return added, removed, modified


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="File integrity monitor")
    parser.add_argument("folder", help="folder to scan")
    parser.add_argument("--init", action="store_true", help="save a new baseline")
    parser.add_argument("--check", action="store_true", help="compare against saved baseline")
    args = parser.parse_args()

    if args.init:
        snapshot = scan_folder(args.folder)
        save_baseline(snapshot)
        print(f"Baseline saved: {len(snapshot)} files recorded.")

    elif args.check:
        old = load_baseline()
        new = scan_folder(args.folder)
        added, removed, modified = compare(old, new)

        if not (added or removed or modified):
            print("✓ No changes detected.")
        else:
            for f in added:
                print(f"[+] NEW FILE: {f}")
            for f in removed:
                print(f"[-] DELETED: {f}")
            for f in modified:
                print(f"[!] MODIFIED: {f}")
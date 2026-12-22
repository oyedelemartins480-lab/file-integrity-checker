"""Record SHA-256 hashes of a folder, then report what changed."""
import argparse, hashlib, json
from pathlib import Path


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def snapshot(folder, skip):
    root = Path(folder)
    return {p.relative_to(root).as_posix(): digest(p) for p in sorted(root.rglob("*"))
            if p.is_file() and not p.is_symlink() and p.resolve() != skip}


def compare(old, new):
    return {"added": sorted(new.keys() - old.keys()),
            "removed": sorted(old.keys() - new.keys()),
            "changed": sorted(k for k in old.keys() & new.keys() if old[k] != new[k])}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["save", "check"])
    p.add_argument("folder")
    p.add_argument("--db", default="hashes.json")
    a = p.parse_args()
    db = Path(a.db)
    current = snapshot(a.folder, db.resolve())
    if a.action == "save":
        db.write_text(json.dumps(current, indent=2))
        print(f"saved {len(current)} hashes")
    else:
        for kind, names in compare(json.loads(db.read_text()), current).items():
            print(f"{kind}: {', '.join(names) or 'none'}")


if __name__ == "__main__":
    main()

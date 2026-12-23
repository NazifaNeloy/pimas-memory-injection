"""Build the files for the Zenodo record of the raw logs.

    .venv-repro/bin/python tools/make_zenodo_bundle.py [--out ~/zenodo_pimas]

It writes into --out (keep it outside iCloud):
  <BLOCK>.zip        one per block folder; unzipped inside data/raw it gives data/raw/<BLOCK>/...
  FILES_SHA256.txt   SHA-256 of every raw file (the lines of data/SHA256SUMS for the blocks included);
                     check with: cd data/raw && shasum -a 256 -c FILES_SHA256.txt
  README.md          the data card (a copy of data/README.md)
  SHA256SUMS         SHA-256 of the three kinds of file above, to check a download

Rules:
  - The record holds exactly the files listed in data/SHA256SUMS. The script stops if a listed file is
    missing or no longer has its recorded checksum, or if a listed block folder holds a file that is
    not listed.
  - A block folder with no listed file (a block that is still running) is left out and named.
  - The zips are deterministic (sorted names, fixed time stamp and permissions), so building twice from
    the same logs on the same machine gives the same zip checksums.
  - It deletes old files in --out only if a previous run of this script made that folder.
"""
import argparse
import hashlib
import os
import shutil
import sys
import zipfile

FIXED_TIME = (1980, 1, 1, 0, 0, 0)
MARKER = ".pimas_zenodo_bundle"
IGNORED = {MARKER, ".DS_Store"}
MAX_FILES = 100          # help.zenodo.org: "You can upload up to 100 files and a total of 50GB."
MAX_BYTES = 50 * 10**9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_manifest(path):
    """Lines 'hash  ./BLOCK/file' (made by `make checksums`) -> {block: {file: hash}}."""
    blocks = {}
    with open(path) as fh:
        for n, line in enumerate(fh, 1):
            if not line.strip():
                continue
            digest, rel = line.rstrip("\n").split(None, 1)
            rel = rel.strip().lstrip("*")
            rel = rel[2:] if rel.startswith("./") else rel
            parts = rel.split("/")
            if len(parts) != 2 or len(digest) != 64:
                raise ValueError(f"{path} line {n}: expected '<sha256>  ./BLOCK/file', got {line.strip()!r}")
            blocks.setdefault(parts[0], {})[parts[1]] = digest
    return blocks


def visible_files(folder):
    return sorted(f for f in os.listdir(folder)
                  if not f.startswith(".") and os.path.isfile(os.path.join(folder, f)))


def check(raw, manifest):
    """Compare the block folders with the manifest -> (blocks to include, folders left out, problems)."""
    folders = sorted(d for d in os.listdir(raw)
                     if not d.startswith(".") and os.path.isdir(os.path.join(raw, d)))
    problems = [f"{b}: listed in the checksums, but the folder is missing" for b in sorted(set(manifest) - set(folders))]
    include, left_out = [], []
    for block in folders:
        listed = manifest.get(block)
        if not listed:
            left_out.append(block)
            continue
        files = visible_files(os.path.join(raw, block))
        problems += [f"{block}/{f}: listed, but missing" for f in sorted(set(listed) - set(files))]
        problems += [f"{block}/{f}: present, but not listed" for f in sorted(set(files) - set(listed))]
        problems += [f"{block}/{f}: its checksum differs from the recorded one"
                     for f in sorted(set(listed) & set(files)) if sha256(os.path.join(raw, block, f)) != listed[f]]
        include.append(block)
    return include, left_out, problems


def write_zip(raw, block, files, dest):
    with zipfile.ZipFile(dest, "w") as zf:
        for f in files:
            info = zipfile.ZipInfo(f"{block}/{f}", date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(os.path.join(raw, block, f), "rb") as fh:
                zf.writestr(info, fh.read(), compresslevel=9)


def prepare_out(out):
    """Make --out ready. Returns an error text, or None."""
    os.makedirs(out, exist_ok=True)
    old = [f for f in os.listdir(out) if f not in IGNORED]
    if old and not os.path.exists(os.path.join(out, MARKER)):
        return f"{out} is not empty and was not made by this script: choose another --out"
    for f in old:
        path = os.path.join(out, f)
        if not os.path.isfile(path):
            return f"{path} is a folder: remove it or choose another --out"
        os.remove(path)
    with open(os.path.join(out, MARKER), "w") as fh:
        fh.write("Made by tools/make_zenodo_bundle.py. A rebuild deletes the other files in this folder.\n")
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the files for the Zenodo record of the raw logs.")
    ap.add_argument("--raw", default=os.environ.get("PIMAS_DATA", "data/raw"))
    ap.add_argument("--sums", default="data/SHA256SUMS")
    ap.add_argument("--card", default="data/README.md")
    ap.add_argument("--out", default=os.path.expanduser("~/zenodo_pimas"))
    args = ap.parse_args(argv)

    manifest = read_manifest(args.sums)
    include, left_out, problems = check(args.raw, manifest)
    if problems:
        print(f"Stopped: the raw logs do not match {args.sums}")
        for p in problems:
            print("  -", p)
        return 1
    if len(include) + 3 > MAX_FILES:
        print(f"Stopped: {len(include) + 3} files is more than Zenodo's {MAX_FILES} per record")
        return 1
    error = prepare_out(args.out)
    if error:
        print("Stopped:", error)
        return 1

    for block in include:
        write_zip(args.raw, block, sorted(manifest[block]), os.path.join(args.out, f"{block}.zip"))
    with open(os.path.join(args.out, "FILES_SHA256.txt"), "w") as fh:
        for block in include:
            for f in sorted(manifest[block]):
                fh.write(f"{manifest[block][f]}  {block}/{f}\n")
    shutil.copyfile(args.card, os.path.join(args.out, "README.md"))
    uploads = sorted(f for f in os.listdir(args.out) if f not in IGNORED)
    with open(os.path.join(args.out, "SHA256SUMS"), "w") as fh:
        for f in uploads:
            fh.write(f"{sha256(os.path.join(args.out, f))}  {f}\n")
    uploads.append("SHA256SUMS")

    total = sum(os.path.getsize(os.path.join(args.out, f)) for f in uploads)
    if total > MAX_BYTES:
        print(f"Warning: {total / 1e9:.1f} GB is more than Zenodo's 50 GB per record")
    n_files = sum(len(manifest[b]) for b in include)
    print(f"Wrote {len(uploads)} files ({total / 1e6:.1f} MB) to {args.out}:")
    print(f"  {len(include)} block zips holding {n_files} raw files, FILES_SHA256.txt, README.md, SHA256SUMS")
    if left_out:
        print("Left out (no file listed in the checksums yet):", ", ".join(left_out))
    with open(args.card) as fh:
        if "[ADD DOI]" in fh.read():
            print("Note: the data card has no DOI yet. Fill it in, then run this script again before uploading.")
    print("Upload every file in that folder to the Zenodo draft (the hidden marker file is not needed).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

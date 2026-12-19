import argparse
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
import fnmatch

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("DANS_BASE_URL", "https://archaeology.datastations.nl")
TOKEN = os.getenv("DANS_API_TOKEN")  # optional; never print it
REPO_ROOT = Path(__file__).resolve().parents[2]
PAUSE_SECONDS = 1  # be polite to the server


def _headers():
    return {"X-Dataverse-key": TOKEN} if TOKEN else {}


def get_latest_version(doi):
    """Fetch the dataset's metadata and file list."""
    r = requests.get(
        f"{BASE_URL}/api/datasets/:persistentId/",
        params={"persistentId": f"doi:{doi}"},
        headers=_headers(),
        timeout=30,
    )
    r.raise_for_status()
    return r.json()["data"]["latestVersion"]


def download_dataset(doi, name, skip=()):
    version = get_latest_version(doi)
    out_dir = REPO_ROOT / "data" / "raw" / "dans" / name
    out_dir.mkdir(parents=True, exist_ok=True)

    log = {
        "doi": doi,
        "base_url": BASE_URL,
        "accessed_utc": datetime.now(timezone.utc).isoformat(),
        "version": f"{version.get('versionNumber')}.{version.get('versionMinorNumber')}",
        "license": version.get("license"),
        "downloaded": [],
        "skipped_restricted": [],
        "skipped_by_filter": [],
    }

    for f in version["files"]:
        df = f["dataFile"]
        rel = Path(f.get("directoryLabel", "")) / df["filename"]

        if f.get("restricted"):
            print(f"Skipping restricted file: {rel}")
            log["skipped_restricted"].append(str(rel))
            continue
        if any(fnmatch.fnmatch(rel.as_posix(), pat) for pat in skip):
            print(f"Skipping (filtered): {rel}")
            log["skipped_by_filter"].append(rel.as_posix())
            continue

        target = out_dir / rel
        if target.exists():
            print(f"Already have: {rel}")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)

        params = {}
        if df.get("originalFileFormat"):  # tabular files are converted by default
            params["format"] = "original"

        print(f"Downloading: {rel}")
        with requests.get(
            f"{BASE_URL}/api/access/datafile/{df['id']}",
            params=params,
            headers=_headers(),
            stream=True,
            timeout=60,
        ) as r:
            r.raise_for_status()
            tmp = target.with_suffix(target.suffix + ".part")
            with open(tmp, "wb") as fh:
                for chunk in r.iter_content(chunk_size=1024 * 1024):
                    fh.write(chunk)
            tmp.rename(target)

        log["downloaded"].append(str(rel))
        time.sleep(PAUSE_SECONDS)

    (out_dir / "download_log.json").write_text(json.dumps(log, indent=2))
    print(f"Done. Log saved to {out_dir / 'download_log.json'}")

def list_files(doi):
    """Print every file in the dataset with its size, without downloading."""
    version = get_latest_version(doi)
    for f in version["files"]:
        df = f["dataFile"]
        rel = Path(f.get("directoryLabel", "")) / df["filename"]
        size_mb = df.get("filesize", 0) / 1_000_000
        flag = " [restricted]" if f.get("restricted") else ""
        print(f"{rel.as_posix()}  ({size_mb:.1f} MB){flag}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("doi", help="e.g. 10.17026/dans-xxx-xxxx (no https://doi.org/ prefix)")
    p.add_argument("name", nargs="?", help="short folder name, e.g. doetinchem-survey")
    p.add_argument("--list", action="store_true", help="list files and sizes, no download")
    p.add_argument("--skip", nargs="*", default=[], help='patterns to skip, e.g. "photos/*" "*.jpg"')
    args = p.parse_args()

    if args.list:
        list_files(args.doi)
    elif args.name:
        download_dataset(args.doi, args.name, args.skip)
    else:
        p.error("please give a folder name, or use --list")
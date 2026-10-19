#!/usr/bin/env python3
"""Fetch every source of the leaderboard read at a pinned revision into data/raw/.

Stdlib only, so it runs before any environment is built. Every revision is an
exact commit hash; the script verifies that git checkouts land on that hash and
records what it fetched, when, and the HTTP status of the authors' repo.

Usage:  python3 -I scripts/fetch.py [--only SOURCE ...] [--workers 8]
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
MANIFEST_DIR = ROOT / "manifest"

HAL_BENCHMARKS = [
    "hal-assistantbench", "hal-corebench-hard", "hal-gaia", "hal-online-mind2web",
    "hal-scicode", "hal-scienceagentbench", "hal-swebench-verified-mini",
    "hal-taubench-airline", "hal-usaco",
]

# Exact revisions. Short forms named in the spec are expanded here after being
# resolved against the hosts on 2026-10-19; see reports/ and the evidence note
# for what each short form turned out to be.
SOURCES: dict[str, dict] = {
    "scaffold_eval": {
        "kind": "git",
        "url": "https://github.com/hardy-education/scaffold_eval.git",
        "rev": "e7ec46439b68badb3f87e55230bcf128c76a992a",  # main HEAD, 2026-09-29
        "dest": "scaffold_eval",
        "role": "primary: the authors' analysis repo (paper footnote 1, section 6); "
                "data/hal_response_matrix.csv and data/harbor_index_data.csv",
        "licence": "MIT (LICENSE file in repo)",
    },
    "hal_response_matrix_hf": {
        "kind": "hf",
        "repo": "razam2/hal-response-matrix",
        "rev": "4a34568c900dc790d3d49e4ab4c2235db280eca9",  # main HEAD, 2026-09-25
        "dest": "razam2_hal-response-matrix",
        "files": ["README.md", ".gitattributes", "09092026_hal_response_matrix.csv"],
        "dirs": [],
        "role": "cross-check: the task-level HAL matrix the paper's Appendix A.1 "
                "(footnote 8) points to",
        "licence": "CC BY 4.0 (dataset card)",
    },
    "eee_datastore": {
        "kind": "hf",
        "repo": "evaleval/EEE_datastore",
        "rev": "31dc7a73be4326daa46cb32b2be012e9740ebfff",  # 'cron: hal 2026-09-27 (246 record(s))'
        "dest": "evaleval_EEE_datastore",
        "files": ["README.md", "USAGE_EEE_datastore.md"]
                 + [f"viewer_parquets/{b}/dataset.parquet" for b in HAL_BENCHMARKS]
                 + [f"flat/indexes/by_collection/{b}.jsonl" for b in HAL_BENCHMARKS],
        "dirs": [f"data/{b}" for b in HAL_BENCHMARKS],
        "role": "cross-check: HAL run-level (aggregate) records named in the spec",
        "licence": "MIT (dataset card)",
    },
    "hal_harness": {
        "kind": "git",
        "url": "https://github.com/princeton-pli/hal-harness.git",
        "rev": "16bb03ebc11577fb5ea6dc8bb6c968387085e6aa",  # main HEAD, 2026-07-01
        "dest": "hal-harness",
        "role": "named in the spec; the HAL harness code (no rollout outcomes)",
        "licence": "none found at this revision",
    },
    "harbor_index": {
        "kind": "git",
        "url": "https://github.com/harbor-framework/harbor-index.git",
        "rev": "5399ea1026fb2c7fc384cf8acd91a7d10fc943f3",  # main HEAD, 2026-08-03
        "dest": "harbor-index",
        "role": "named in the spec; Harbor Index task definitions and leaderboard tooling",
        "licence": "none found at this revision",
    },
    "paper": {
        "kind": "http",
        "dest": "arxiv_2610.00651v1",
        "files": {
            "2610.00651v1.pdf": "https://arxiv.org/pdf/2610.00651v1",
            "2610.00651v1.html": "https://arxiv.org/html/2610.00651v1",
        },
        "role": "the paper under read (v1, submitted 2026-09-30)",
        "licence": "CC BY 4.0 (arXiv abs page)",
    },
}

STATUS_CHECKS = [
    "https://github.com/hardy-education/scaffold_eval",
    "https://github.com/hardy-education/scaffold_eval.git/info/refs?service=git-upload-pack",
]

UA = {"User-Agent": "poisson-labs-leaderboard-read/0.1 (fetch.py)"}


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def http_get(url: str, retries: int = 4, timeout: int = 120) -> bytes:
    last: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:  # noqa: PERF203
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"GET failed after {retries} tries: {url}: {last}")


def http_status(url: str) -> int:
    req = urllib.request.Request(url, headers=UA, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code


def download(url: str, dest: Path) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = http_get(url)
    dest.write_bytes(data)
    return {"path": str(dest.relative_to(RAW)), "url": url, "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}


def hf_list_dir(repo: str, rev: str, path: str) -> list[dict]:
    url = f"https://huggingface.co/api/datasets/{repo}/tree/{rev}/{path}?recursive=true"
    entries = json.loads(http_get(url))
    return [e for e in entries if e.get("type") == "file"]


def fetch_hf(key: str, src: dict, workers: int) -> dict:
    dest_root = RAW / src["dest"]
    files = list(src["files"])
    listed: dict[str, dict] = {}
    for d in src.get("dirs", []):
        for e in hf_list_dir(src["repo"], src["rev"], d):
            files.append(e["path"])
            listed[e["path"]] = e
    base = f"https://huggingface.co/datasets/{src['repo']}/resolve/{src['rev']}/"
    results: list[dict] = []
    with cf.ThreadPoolExecutor(max_workers=workers) as pool:
        futs = {pool.submit(download, base + p, dest_root / p): p for p in files}
        for fut in cf.as_completed(futs):
            results.append(fut.result())
    size_mismatch = [r for r in results
                     if r["path"].split("/", 1)[1] in listed
                     and listed[r["path"].split("/", 1)[1]].get("size") not in (None, r["bytes"])]
    return {"files": sorted(results, key=lambda r: r["path"]),
            "n_files": len(results),
            "size_mismatches_vs_hf_listing": size_mismatch}


def fetch_git(key: str, src: dict) -> dict:
    dest = RAW / src["dest"]
    if not (dest / ".git").exists():
        subprocess.run(["git", "clone", "--quiet", "--no-checkout", src["url"], str(dest)], check=True)
    subprocess.run(["git", "-C", str(dest), "checkout", "--quiet", "--detach", src["rev"]], check=True)
    head = subprocess.run(["git", "-C", str(dest), "rev-parse", "HEAD"], check=True,
                          capture_output=True, text=True).stdout.strip()
    if head != src["rev"]:
        raise RuntimeError(f"{key}: checked out {head}, wanted {src['rev']}")
    meta = subprocess.run(["git", "-C", str(dest), "log", "-1", "--format=%H%n%cI%n%an%n%s"],
                          check=True, capture_output=True, text=True).stdout.strip().split("\n")
    tracked = subprocess.run(["git", "-C", str(dest), "ls-files"], check=True,
                             capture_output=True, text=True).stdout.split()
    return {"head": meta[0], "committed": meta[1], "author": meta[2], "subject": meta[3],
            "n_tracked_files": len(tracked)}


def fetch_http(key: str, src: dict) -> dict:
    dest_root = RAW / src["dest"]
    results = [download(url, dest_root / name) for name, url in src["files"].items()]
    return {"files": results, "n_files": len(results)}


def build_manifest(fetch_log: dict) -> dict:
    rows: list[dict] = []
    for key, src in SOURCES.items():
        root = RAW / src["dest"]
        if not root.exists():
            continue
        for p in sorted(root.rglob("*")):
            if p.is_dir() or ".git" in p.relative_to(root).parts:
                continue
            rows.append({
                "source": key,
                "revision": src.get("rev", ""),
                "path": str(p.relative_to(RAW)),
                "bytes": p.stat().st_size,
                "sha256": sha256_of(p),
            })
    summary = {}
    for key in SOURCES:
        mine = [r for r in rows if r["source"] == key]
        summary[key] = {"n_files": len(mine), "bytes": sum(r["bytes"] for r in mine),
                        "revision": SOURCES[key].get("rev", ""),
                        "licence": SOURCES[key]["licence"], "role": SOURCES[key]["role"]}
    manifest = {"generated_utc": fetch_log["finished_utc"], "n_files": len(rows),
                "bytes": sum(r["bytes"] for r in rows), "sources": summary, "files": rows}
    MANIFEST_DIR.mkdir(exist_ok=True)
    (MANIFEST_DIR / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    with (MANIFEST_DIR / "manifest.csv").open("w") as fh:
        fh.write("source,revision,path,bytes,sha256\n")
        for r in rows:
            fh.write(f"{r['source']},{r['revision']},{r['path']},{r['bytes']},{r['sha256']}\n")
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None, help="subset of source keys")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    keys = args.only or list(SOURCES)
    unknown = set(keys) - set(SOURCES)
    if unknown:
        sys.exit(f"unknown source(s): {sorted(unknown)}")

    RAW.mkdir(parents=True, exist_ok=True)
    log: dict = {"started_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                 "status_checks": {}, "sources": {}}
    for url in STATUS_CHECKS:
        log["status_checks"][url] = {"http_status": http_status(url),
                                     "checked_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
        print(f"status {log['status_checks'][url]['http_status']}  {url}")

    for key in keys:
        src = SOURCES[key]
        t0 = time.time()
        print(f"fetch {key} ({src['kind']}) ...", flush=True)
        if src["kind"] == "git":
            info = fetch_git(key, src)
        elif src["kind"] == "hf":
            info = fetch_hf(key, src, args.workers)
        else:
            info = fetch_http(key, src)
        info["seconds"] = round(time.time() - t0, 1)
        log["sources"][key] = info
        print(f"  done in {info['seconds']}s", flush=True)

    log["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    MANIFEST_DIR.mkdir(exist_ok=True)
    (MANIFEST_DIR / "fetch_log.json").write_text(json.dumps(log, indent=1) + "\n")
    manifest = build_manifest(log)
    print(f"manifest: {manifest['n_files']} files, {manifest['bytes']:,} bytes")
    for k, v in manifest["sources"].items():
        print(f"  {k:24s} {v['n_files']:6d} files {v['bytes']:>12,} bytes  @ {v['revision'][:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

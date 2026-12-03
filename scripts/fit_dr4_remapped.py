"""Fit the hosts whose DR4 source_id differs from DR3 (scripts/fetch_dr4_remapped.py).

Runs the release-day pipeline (scripts/release_day.py, --source cache) on only those hosts,
using results/dr4_remap/dr3_to_dr4_map.csv for the DR3 -> DR4 ids and the remapped DataLink
cache data/raw/dr4/epoch_astrometry_remapped/. Rank-0 rows of the map are the hosts; a second
DR4 source within the split radius (a DR3 source resolved in DR4) is fitted too, as an extra row
named "<host> [DR4 neighbour]" with the host's stellar parameters (its own mass is unknown, so its
mass limits are indicative only).

    .venv/bin/python scripts/fit_dr4_remapped.py --out results/dr4_remap/fit --procs 6
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import release_day  # noqa: E402


def remapped_hosts(build_hosts, map_csv: Path):
    m = pd.read_csv(map_csv)

    def build(limit=None):
        h = build_hosts(limit=None)
        h = h[h["source_id"].astype("int64").isin(m["dr3_source_id"])].copy()
        rows = []
        for _, r in m.sort_values(["dr3_source_id", "rank"]).iterrows():
            host = h[h["source_id"].astype("int64") == r["dr3_source_id"]]
            if host.empty:
                continue
            row = host.iloc[0].copy()
            row["_dr4"] = int(r["dr4_source_id"])
            if r["rank"] > 0:
                row["hostname"] = f"{row['hostname']} [DR4 neighbour]"
                row["named_target"] = False
            rows.append(row)
        return pd.DataFrame(rows).reset_index(drop=True)
    return build


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=ROOT / "results/dr4_remap/fit")
    ap.add_argument("--map", type=Path, default=ROOT / "results/dr4_remap/dr3_to_dr4_map.csv")
    ap.add_argument("--cache", type=Path, default=ROOT / "data/raw/dr4/epoch_astrometry_remapped")
    ap.add_argument("--procs", type=int, default=6)
    args = ap.parse_args()

    # release_day reads <raw-dir>/epoch_astrometry: point a view at the remapped cache
    view = args.out.parent / "raw_view"
    view.mkdir(parents=True, exist_ok=True)
    link = view / "epoch_astrometry"
    if not link.exists():
        link.symlink_to(args.cache.resolve())

    release_day.build_hosts = remapped_hosts(release_day.build_hosts, args.map)
    release_day.map_source_ids = lambda hosts, mode: hosts["_dr4"].astype("int64")
    release_day.main(["--source", "cache", "--out", str(args.out), "--raw-dir", str(view),
                      "--procs", str(args.procs)])


if __name__ == "__main__":
    main()

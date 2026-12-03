"""Fetch DR4 epoch astrometry for hosts whose DR3 source_id returned no DR4 data.

Input: a gaiadr4.dr3_neighbourhood extract (CSV) for those DR3 ids. Each DR3 id is mapped to
its probable_match DR4 source (else the nearest); a second DR4 source within --split-arcsec is
reported (a DR3 source split in DR4, e.g. an unresolved binary) and fetched too, but only the
primary match is the host. Writes:
  <raw>/epoch_astrometry_remapped/   DataLink zips + manifest.json (separate from the main run's cache)
  <out>/dr3_to_dr4_map.csv           dr3_source_id, dr4_source_id, angular_distance, magnitude_difference, rank
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from companions.archive import DataLinkSource  # noqa: E402


def build_map(nb: pd.DataFrame, split_arcsec: float) -> pd.DataFrame:
    nb = nb.copy()
    nb.columns = [c.lower() for c in nb.columns]
    dr3 = next(c for c in nb.columns if c.startswith("dr3_source_id"))
    dr4 = next(c for c in nb.columns if c in ("dr4_source_id", "source_id"))
    nb = nb.rename(columns={dr3: "dr3_source_id", dr4: "dr4_source_id"})
    # host = DPAC's probable_match when given, else the nearest DR4 source
    pm = nb["probable_match"].astype(str).str.lower().eq("true") if "probable_match" in nb else False
    nb["_pm"] = ~pd.Series(pm, index=nb.index).astype(bool)
    nb = nb.sort_values(["dr3_source_id", "_pm", "angular_distance"]).drop(columns="_pm")
    nb["rank"] = nb.groupby("dr3_source_id").cumcount()
    # angular_distance is in mas in the DR3 neighbourhood tables
    keep = (nb["rank"] == 0) | (nb["angular_distance"] <= split_arcsec * 1e3)
    cols = ["dr3_source_id", "dr4_source_id", "angular_distance", "magnitude_difference",
            "probable_match", "rank"]
    return nb.loc[keep, [c for c in cols if c in nb.columns]].reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("neighbourhood_csv", type=Path)
    ap.add_argument("--raw-dir", type=Path, default=ROOT / "data/raw/dr4")
    ap.add_argument("--out", type=Path, default=ROOT / "results/dr4_remap")
    ap.add_argument("--split-arcsec", type=float, default=1.0)
    args = ap.parse_args()

    cfg = json.loads((ROOT / "config/release_day.json").read_text())
    m = build_map(pd.read_csv(args.neighbourhood_csv), args.split_arcsec)
    args.out.mkdir(parents=True, exist_ok=True)
    m.to_csv(args.out / "dr3_to_dr4_map.csv", index=False)
    print(m.to_string())

    ids = sorted(set(m["dr4_source_id"].astype("int64")))
    src = DataLinkSource(cfg["data_release"], args.raw_dir / "epoch_astrometry_remapped",
                         retrieval_type=cfg["retrieval_type"], data_structure=cfg["data_structure"],
                         batch_size=cfg["batch_size"], retries=cfg["retries"],
                         backoff_s=cfg["backoff_s"])
    tabs = src.fetch(ids)
    for sid in ids:
        n = len(tabs[sid]) if sid in tabs else 0
        print(f"{sid}: {n} epoch rows")
    if src.failed:
        print("FAILED:", src.failed)


if __name__ == "__main__":
    main()

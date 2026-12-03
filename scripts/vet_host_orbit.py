"""Robustness vetting of a host "orbit" detection (CLAUDE.md section 5: stability across data cuts).

For each DR4 source_id (epochs from the local DataLink cache), on the 6p model:
  full       ML orbit search on all epochs (P, e, dlnl2), as in the release-day cascade
  drop k/5   five time blocks of transits, one dropped at a time (the cascade's stability test)
  halves     odd / even transits fitted separately (independent halves of the same time span)
  outliers   per-transit share of the orbit's chi^2 improvement; refit with the 1, 2, 3 most
             influential transits removed (an orbit driven by a few scans collapses)
  e_max      refit with eccentricity capped at 0.7 (a signal living at the e = 0.95 bound is suspect)
Writes results/vetting/<name>_robustness.csv and prints a summary.

    .venv/bin/python scripts/vet_host_orbit.py TOI-1130 HATS-24
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from companions.archive import ZipCacheSource  # noqa: E402
from companions.cascade import N_STABILITY_BLOCKS, subset_epochs  # noqa: E402
from companions.epoch import EpochData  # noqa: E402
from companions.search import search_orbit_ml  # noqa: E402

MODEL = "6p"


def run(ep, label, **kw):
    r = search_orbit_ml(ep, model=MODEL, **kw)
    return dict(test=label, period_d=r.period * 365.25, e=r.e, dlnl2=r.dlnl2,
                n_transit=int(ep.transit.max() + 1)), r


def keep_transits(ep, mask_tr):
    return subset_epochs(ep, mask_tr[ep.transit])


def vet(name: str, sid: int, tables) -> pd.DataFrame:
    ep = EpochData.from_table(tables[sid], sid)
    rows = []
    row, full = run(ep, "full")
    rows.append(row)
    ntr = ep.transit.max() + 1

    t_tr = np.array([ep.t[ep.transit == k].mean() for k in range(ntr)])
    edges = np.quantile(t_tr, np.linspace(0, 1, N_STABILITY_BLOCKS + 1))
    block = np.clip(np.searchsorted(edges, t_tr, side="right") - 1, 0, N_STABILITY_BLOCKS - 1)
    for b in range(N_STABILITY_BLOCKS):
        rows.append(run(keep_transits(ep, block != b), f"drop {b + 1}/5")[0])

    order = np.argsort(t_tr)
    half = np.zeros(ntr, bool)
    half[order[::2]] = True
    rows.append(run(keep_transits(ep, half), "odd transits")[0])
    rows.append(run(keep_transits(ep, ~half), "even transits")[0])

    # per-transit chi^2 improvement of the orbit over the single star (each at its own ML noise)
    def per_transit_chi2(res, s_ccd, s_tr):
        var = ep.sigma ** 2 + s_ccd ** 2
        return np.bincount(ep.transit, weights=res ** 2 / var, minlength=ntr) / (1 + 0 * s_tr)
    gain = (per_transit_chi2(full.star.fit.residuals, full.star.s_ccd, full.star.s_tr)
            - per_transit_chi2(full.fit.residuals, full.s_ccd, full.s_tr))
    top = np.argsort(gain)[::-1]
    share = gain[top[:3]].sum() / max(gain.sum(), 1e-9)
    for k in (1, 2, 3):
        mask = np.ones(ntr, bool)
        mask[top[:k]] = False
        rows.append(run(keep_transits(ep, mask), f"drop top-{k} transits")[0])
    rows.append(run(ep, "e <= 0.7", e_max=0.7)[0])

    df = pd.DataFrame(rows)
    df.insert(0, "hostname", name)
    df["top3_share_of_gain"] = share
    df["top3_transit_times_yr"] = ";".join(f"{2017.5 + t_tr[i]:.3f}" for i in top[:3])
    return df


def main():
    names = sys.argv[1:] or ["TOI-1130", "HATS-24"]
    hosts = pd.read_csv(ROOT / "results/dr4/results.csv")
    hosts = hosts[hosts.hostname.isin(names)]
    ids = hosts.source_id.astype("int64").tolist()
    tables = ZipCacheSource(ROOT / "data/raw/dr4/epoch_astrometry").fetch(ids)
    out = ROOT / "results/vetting"
    out.mkdir(parents=True, exist_ok=True)
    for _, h in hosts.iterrows():
        df = vet(h.hostname, int(h.source_id), tables)
        df.to_csv(out / f"{h.hostname.replace(' ', '_')}_robustness.csv", index=False, float_format="%.4g")
        print(df.drop(columns=["top3_transit_times_yr"]).to_string(index=False))
        print(f"  top-3 transits: {df.top3_transit_times_yr.iloc[0]}  "
              f"share of orbit gain {df.top3_share_of_gain.iloc[0]:.2f}\n", flush=True)


if __name__ == "__main__":
    main()

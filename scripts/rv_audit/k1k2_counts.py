"""RV audit kill checks K1 (scoop cuts) and K2 (archive overlap counts).

K1 drops a candidate (reason recorded) when any of these holds:
  confirmed      gaia_confirmed_id is set (Gaia-N, published as confirmed by DPAC)
  dpac_flag      DPAC comment marks a false positive: SB2, SB2?, SB1, SPURIOUS, SIB, DIB
  dpac_rv_fit    the source is in gaiadr4.rv_constrained_single_systems, rv_constrained_multiple_systems
                 or rv_combined_orbital_solutions: DPAC already fitted DR4 astrometry jointly with
                 archival ground RVs (HARPS-RVBank, CLS, CARMENES DR1, SOPHIE, DACE...)
  literature     listed in notes/rv_audit/k1_droplist.csv (K1 literature search, 2026-12-03)
  known_system   a known exoplanet host (known_system set) not caught by the rules above. Its
                 companion is published, and the period comparison is left to DPAC's tables.

K2, for the remaining candidates matched in results/rv-audit/k2_matches.csv:
  N_RV  = number of distinct nights (floor(BJD - 0.5)) with a finite RV, all archives together.
          HARPS: RVBank v2 when the star is in it, else v1 (never both).
  span  = last minus first RV epoch [d]
  pass  = N_RV >= 8 and (span >= 0.5 P_Gaia or K_pred >= 3 x median RV error)
Candidates with no DR4 orbit (acceleration-only) have no P or K and cannot pass.
KILL if fewer than 20 candidates pass.

Outputs: results/rv-audit/k1_cuts.csv, k2_rv_stats.csv, k2_summary.json
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/rv-audit"
RAWC = ROOT / "data/raw/rv_audit/dr4_cands"
RVD = ROOT / "data/raw/rv_audit/rvs_full"
FLAGS = {"SB2", "SB2?", "SB1", "SPURIOUS", "SIB", "DIB"}


def read_vz(path):
    lines = [l for l in path.read_text().splitlines() if l and not l.startswith("#")]
    if len(lines) < 4:
        return pd.DataFrame()
    df = pd.DataFrame([l.split("\t") for l in lines[3:]], columns=[h.strip() for h in lines[0].split("\t")])
    return df.apply(lambda s: pd.to_numeric(s.str.strip(), errors="coerce"))


def load_rvs(archive, star):
    stem = star.replace("/", "_").replace(" ", "_")
    if archive == "CARMENES_DR1":
        p = RVD / archive / f"{stem}.csv"
        if not p.read_text()[:3] == "BJD":  # SVO returns an HTML page when DR1 has no SERVAL RVs
            print(f"  {archive} {star}: no SERVAL RV file in DR1 (HTML reply); counted as 0 RVs")
            return pd.DataFrame(columns=["bjd", "rv", "err"])
        df = pd.read_csv(p)
        return pd.DataFrame(dict(bjd=df.BJD, rv=df.RVC, err=df.E_RVC))
    df = read_vz(RVD / archive / f"{stem}.tsv")
    if df.empty:
        return pd.DataFrame(columns=["bjd", "rv", "err"])
    if archive.startswith("HARPS"):
        return pd.DataFrame(dict(bjd=df.BJD, rv=df.DRVmlcnzp, err=df.e_DRVmlcnzp))
    return pd.DataFrame(dict(bjd=df.BJD, rv=df.RVcor, err=df.e_RVcor))


def k1(c):
    rvt = set()
    for t in ["rv_constrained_single_systems", "rv_constrained_multiple_systems", "rv_combined_orbital_solutions"]:
        rvt |= set(pd.read_csv(RAWC / f"{t}.csv", usecols=["source_id"]).source_id)
    lit = pd.read_csv(ROOT / "notes/rv_audit/k1_droplist.csv")
    lit_asoi = set(lit[lit.id_type == "gaia_asoi"].identifier)
    lit_sid = set(pd.to_numeric(lit[lit.id_type == "source_id"].identifier, errors="coerce").dropna().astype(np.int64))
    reasons = []
    for r in c.itertuples():
        why = []
        if isinstance(r.gaia_confirmed_id, str):
            why.append("confirmed")
        if isinstance(r.dpac_comment, str) and r.dpac_comment in FLAGS:
            why.append("dpac_flag")
        if r.source_id in rvt:
            why.append("dpac_rv_fit")
        if r.asoi in lit_asoi or r.source_id in lit_sid:
            why.append("literature")
        if not why and isinstance(r.known_system, str):
            why.append("known_system")
        reasons.append(";".join(why))
    c = c.assign(k1_drop=reasons)
    c[["source_id", "asoi", "k1_drop", "known_system", "dpac_comment", "gaia_confirmed_id"]].to_csv(
        OUT / "k1_cuts.csv", index=False)
    return c, len(rvt & set(c.source_id))


def main():
    c = pd.read_csv(OUT / "candidates.csv")
    c, n_rvt = k1(c)
    keep = c[c.k1_drop == ""]
    m = pd.read_csv(OUT / "k2_matches.csv")
    rows = []
    for sid, grp in m.groupby("source_id"):
        archs = set(grp.archive)
        use = grp[~((grp.archive == "HARPS_v1") & ("HARPS_v2" in archs))]
        parts = []
        for a, s in use[["archive", "star"]].itertuples(index=False):
            d = load_rvs(a, s).dropna()
            d["archive"] = a
            parts.append(d)
        d = pd.concat(parts) if parts else pd.DataFrame(columns=["bjd", "rv", "err", "archive"])
        cc = c[c.source_id == sid].iloc[0]
        nights = np.unique(np.floor(d.bjd - 0.5)).size if len(d) else 0
        span = float(d.bjd.max() - d.bjd.min()) if len(d) else 0.0
        mederr = float(np.median(d.err)) if len(d) else np.nan
        P, K = cc.period_d, cc.K_pred_ms
        span_ok = bool(np.isfinite(P) and span >= 0.5 * P)
        k_ok = bool(np.isfinite(K) and np.isfinite(mederr) and K >= 3 * mederr)
        per_arch = {a: int(np.unique(np.floor(x.bjd - 0.5)).size) for a, x in d.groupby("archive")}
        # descriptive only (not a verdict): RV rms after removing each archive's median
        rv_rms = float(np.std(np.concatenate([x.rv - np.median(x.rv) for _, x in d.groupby("archive")]))) \
            if len(d) > 1 else np.nan
        rows.append(dict(source_id=sid, asoi=cc.asoi, k1_drop=cc.k1_drop, stars=";".join(use.star.unique()),
                         archives=";".join(sorted(per_arch)), nights_by_archive=json.dumps(per_arch),
                         n_rv_meas=len(d), n_rv_nights=nights, span_d=span, median_err_ms=mederr, rv_rms_ms=rv_rms,
                         period_d=P, K_pred_ms=K, m2_mj=cc.m2_mj_used, G=cc.phot_g_mean_mag,
                         span_ok=span_ok, k_ok=k_ok,
                         k2_pass=bool(nights >= 8 and (span_ok or k_ok))))
    s = pd.DataFrame(rows)
    s.to_csv(OUT / "k2_rv_stats.csv", index=False)
    rem = s[s.k1_drop == ""]
    summ = dict(
        n_asoi=len(c), k1_dropped=int((c.k1_drop != "").sum()),
        k1_reasons={k: int(v) for k, v in c.k1_drop.str.split(";").explode().value_counts().items() if k},
        n_asoi_in_dpac_rv_tables=n_rvt, k1_remaining=len(keep),
        k2_matched_any_archive_all=int(m.source_id.nunique()),
        k2_matched_after_k1=int(len(rem)),
        k2_matched_after_k1_by_archive={a: int(rem.archives.str.contains(a).sum())
                                         for a in ["HARPS_v2", "HARPS_v1", "HIRES", "CARMENES_DR1"]},
        k2_after_k1_with_dr4_orbit=int(rem.period_d.notna().sum()),
        k2_after_k1_ge8_nights=int((rem.n_rv_nights >= 8).sum()),
        k2_pass=int(rem.k2_pass.sum()),
        k2_pass_by_archive={a: int(rem[rem.k2_pass].archives.str.contains(a).sum())
                            for a in ["HARPS_v2", "HARPS_v1", "HIRES", "CARMENES_DR1"]},
        k2_pass_ignoring_k1=int(s.k2_pass.sum()),
        kill=bool(rem.k2_pass.sum() < 20),
    )
    (OUT / "k2_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))
    print(rem.sort_values("k2_pass", ascending=False)[["asoi", "stars", "archives", "n_rv_nights", "span_d",
          "median_err_ms", "rv_rms_ms", "period_d", "K_pred_ms", "m2_mj", "k2_pass"]].to_string())


if __name__ == "__main__":
    main()

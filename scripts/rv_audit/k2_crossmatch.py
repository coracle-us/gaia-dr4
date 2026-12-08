"""RV audit K2, part 1: positional cross-match of the DR4 ASOI candidates with public RV archives.

Archive target lists (VizieR CfA mirror, 2026-12-03; the Strasbourg VizieR answered 404 that day):
  harps_v2_targets.tsv   J/A+A/683/A125/table1  HARPS RVBank v2 (Perdelwitz+2024; corrected RVs 20-Apr-2026)
  harps_v1_targets.tsv   J/A+A/636/A74/list     HARPS RVBank v1 (Trifonov+2020)
  hires_targets.tsv      J/AJ/153/208/targets   HIRES (Butler+2017; RVs corrected by Tal-Or+2019)
  carmenes_dr1_targets.tsv J/A+A/670/A139/table1 CARMENES GTO DR1 (Ribas+2023)
SOPHIE/ELODIE: the OHP archive was offline (HTTP 403, "temporarily unavailable ... new archive
early 2027"), so it is not used.

The archive positions have an uncertain epoch, so each candidate is propagated with its DR4 proper
motion from 2017.5 to both 2000.0 and 2016.0. The smaller separation counts, and the match
radius is 5 arcsec. Output: results/rv-audit/k2_matches.csv (one row per candidate x archive star).
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ARC = ROOT / "data/raw/rv_audit/archives"
OUT = ROOT / "results/rv-audit"
RADIUS_AS = 5.0


def read_vizier_tsv(path):
    lines = [l for l in path.read_text().splitlines() if l and not l.startswith("#")]
    hdr = lines[0].split("\t")
    data = [l.split("\t") for l in lines[3:]]
    df = pd.DataFrame(data, columns=hdr)
    return df.apply(lambda s: s.str.strip())


def archives():
    out = []
    h2 = read_vizier_tsv(ARC / "harps_v2_targets.tsv")
    out.append(pd.DataFrame(dict(archive="HARPS_v2", star=h2.Target, ra=h2._RAJ2000, dec=h2._DEJ2000,
                                 simbad=h2.SimbadName, n_listed=np.nan)))
    h1 = read_vizier_tsv(ARC / "harps_v1_targets.tsv")
    out.append(pd.DataFrame(dict(archive="HARPS_v1", star=h1.Name, ra=h1._RAJ2000, dec=h1._DEJ2000,
                                 simbad=h1.SimbadName, n_listed=h1.Nrv)))
    hi = read_vizier_tsv(ARC / "hires_targets.tsv")
    out.append(pd.DataFrame(dict(archive="HIRES", star=hi.Name, ra=hi._RA, dec=hi._DE,
                                 simbad=hi.SimbadName, n_listed=hi.Nrv)))
    ca = read_vizier_tsv(ARC / "carmenes_dr1_targets.tsv")
    out.append(pd.DataFrame(dict(archive="CARMENES_DR1", star=ca.Karmn, ra=ca._RA, dec=ca._DE,
                                 simbad=ca.Name, n_listed=ca.NRVC)))
    a = pd.concat(out, ignore_index=True)
    for k in ["ra", "dec", "n_listed"]:
        a[k] = pd.to_numeric(a[k], errors="coerce")
    return a.dropna(subset=["ra", "dec"])


def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], -1)


def main():
    c = pd.read_csv(OUT / "candidates.csv")
    c = c.dropna(subset=["ra_use", "dec_use"])
    a = archives()
    ua = unit(a.ra.values, a.dec.values)
    pmra = c.pmra_use.fillna(0).values
    pmdec = c.pmdec_use.fillna(0).values
    best = np.full((len(c), len(a)), np.inf)
    for ep in (2000.0, 2016.0):
        dt = ep - 2017.5
        dec = c.dec_use.values + pmdec * dt / 3.6e6
        ra = c.ra_use.values + pmra * dt / 3.6e6 / np.cos(np.radians(c.dec_use.values))
        uc = unit(ra, dec)
        cosd = np.clip(uc @ ua.T, -1, 1)
        best = np.minimum(best, np.degrees(np.arccos(cosd)) * 3600)
    ic, ia = np.nonzero(best < RADIUS_AS)
    m = pd.concat([c.iloc[ic][["source_id", "asoi", "phot_g_mean_mag", "period_d", "K_pred_ms",
                               "m2_mj_used", "known_system"]].reset_index(drop=True),
                   a.iloc[ia][["archive", "star", "simbad", "n_listed"]].reset_index(drop=True)], axis=1)
    m["sep_arcsec"] = best[ic, ia]
    m.to_csv(OUT / "k2_matches.csv", index=False)
    print(f"archive stars: {a.groupby('archive').size().to_dict()}")
    print(f"matches: {len(m)} rows, {m.source_id.nunique()} candidates")
    print(m.groupby("archive").source_id.nunique().to_string())


if __name__ == "__main__":
    main()

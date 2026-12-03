"""RV audit, step 0: one row per Gaia DR4 astrometric exoplanet/BD candidate (Gaia-ASOI-*).

Inputs (anonymous ESA TAP sync queries, 2026-12-03; raw files never edited):
  data/raw/rv_audit/dr4_cands/gaia_exoplanet_candidates.csv  SELECT * FROM gaiadr4.gaia_exoplanet_candidates
  data/raw/rv_audit/dr4_cands/nss_two_body_orbit_asoi.csv    nss_two_body_orbit rows of the ASOI sources
  data/raw/rv_audit/dr4_cands/nss_masses_asoi.csv            nss_masses rows of the ASOI sources
  data/raw/rv_audit/dr4_cands/nss_acceleration_astro_asoi.csv
  data/raw/rv_audit/dr4_cands/gaia_source_asoi.csv           selected gaia_source columns

Output: results/rv-audit/candidates.csv

Adopted orbit: the nss_two_body_orbit row whose solution_type is listed in the candidate's
solution_type, preferring Orbital > OrbitalAlternative > OrbitalPoorlyConstrained >
AstroSpectroSB1 > SB1. Expected RV semi-amplitude of the primary, treating the photocentre
orbit as the primary's orbit (dark companion, the audit's model assumption):
    a1 [AU] = a0 [mas] / parallax [mas]
    K [m/s] = 4740.47 * 2 pi a1 sin(i) / (P[yr] sqrt(1 - e^2))
For SB1/AstroSpectroSB1 solutions DR4's own semi_amplitude_primary is used instead.
Companion mass: nss_masses m2 if given, else m2_lower (the dark-companion value) and a flag.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/rv_audit/dr4_cands"
OUT = ROOT / "results/rv-audit"
MSUN_MJ = 1047.57
PREF = ["Orbital", "OrbitalAlternative", "OrbitalPoorlyConstrained", "AstroSpectroSB1", "SB1"]


def adopt_orbit(cand_types: str, orbs: pd.DataFrame):
    listed = set(str(cand_types).split(";"))
    for t in PREF:
        if t in listed:
            hit = orbs[orbs.solution_type == t]
            if len(hit):
                return hit.iloc[0]
    return None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    c = pd.read_csv(RAW / "gaia_exoplanet_candidates.csv", dtype=str).fillna("")
    c = c[c.gaia_candidate_id.str.startswith("Gaia-ASOI")].copy()
    c["source_id"] = c.source_id.astype(np.int64)
    o = pd.read_csv(RAW / "nss_two_body_orbit_asoi.csv", low_memory=False)
    m = pd.read_csv(RAW / "nss_masses_asoi.csv")
    a = pd.read_csv(RAW / "nss_acceleration_astro_asoi.csv")
    g = pd.read_csv(RAW / "gaia_source_asoi.csv")
    og = dict(tuple(o.groupby("source_id")))
    mg = m.drop_duplicates("source_id").set_index("source_id")
    acc_ids = set(a.source_id)
    gs = g.set_index("source_id")

    rows = []
    for r in c.itertuples(index=False):
        sid = r.source_id
        row = dict(source_id=sid, asoi=r.gaia_candidate_id, gaia_confirmed_id=r.gaia_confirmed_id,
                   known_system=r.known_system, origin=r.origin, cand_solution_type=r.solution_type,
                   dpac_comment=r.comments, has_accel_solution=sid in acc_ids)
        if sid in gs.index:
            s = gs.loc[sid]
            for k in ["ra", "dec", "parallax", "pmra", "pmdec", "phot_g_mean_mag", "bp_rp", "grvs_mag",
                      "radial_velocity", "radial_velocity_error", "rv_nb_transits", "rv_assumed_sb2",
                      "fraction_double_lined", "vbroad", "ruwe", "teff", "logg"]:
                row[k] = s[k]
        orb = adopt_orbit(r.solution_type, og[sid]) if sid in og else None
        if orb is not None:
            row.update(orbit_type=orb.solution_type, period_d=orb.period, period_err=orb.period_error,
                       ecc=orb.eccentricity, ecc_err=orb.eccentricity_error, a0_mas=orb.semi_major_axis,
                       a0_err=orb.semi_major_axis_error, inc_deg=orb.inclination, inc_err=orb.inclination_error,
                       omega_deg=orb.arg_periastron, Omega_deg=orb.pos_ascending_node,
                       t_peri=orb.t_periastron, nss_parallax=orb.parallax, nss_parallax_err=orb.parallax_error,
                       nss_ra=orb.ra, nss_dec=orb.dec, nss_pmra=orb.pmra, nss_pmdec=orb.pmdec,
                       significance=orb.significance, K_dr4_kms=orb.semi_amplitude_primary)
        if sid in mg.index:
            mm = mg.loc[sid]
            row.update(m1=mm.m1, m2=mm.m2, m2_lower=mm.m2_lower, m2_upper=mm.m2_upper,
                       mass_flag=mm.flag, exo_proba=mm.exoplanet_candidate_hrd_proba)
        rows.append(row)
    df = pd.DataFrame(rows)

    # positions / proper motions: catalogue values, else the NSS solution's (accelerating or
    # orbit-solution stars have null catalogue astrometry in DR4)
    for k, nk in [("ra", "nss_ra"), ("dec", "nss_dec"), ("pmra", "nss_pmra"), ("pmdec", "nss_pmdec"),
                  ("parallax", "nss_parallax")]:
        df[k + "_use"] = df[k].where(df[k].notna(), df.get(nk))
    plx = df.nss_parallax.where(df.nss_parallax.notna(), df.parallax)
    P_yr = df.period_d / 365.25
    a1 = df.a0_mas / plx
    sini = np.abs(np.sin(np.radians(df.inc_deg)))
    df["K_pred_ms"] = 4740.47 * 2 * np.pi * a1 * sini / (P_yr * np.sqrt(1 - df.ecc ** 2))
    sb = df.orbit_type.isin(["SB1", "AstroSpectroSB1"]) & df.K_dr4_kms.notna()
    df.loc[sb, "K_pred_ms"] = df.loc[sb, "K_dr4_kms"] * 1000
    df["m2_mj"] = df.m2 * MSUN_MJ
    df["m2_mj_used"] = df.m2.where(df.m2.notna(), df.m2_lower) * MSUN_MJ
    df["m2_from_lower"] = df.m2.isna() & df.m2_lower.notna()
    df.to_csv(OUT / "candidates.csv", index=False)
    print(f"{len(df)} ASOI candidates; with adopted DR4 orbit {df.period_d.notna().sum()}; "
          f"acceleration-only {(df.period_d.isna() & df.has_accel_solution).sum()}; "
          f"no DR4 solution row {(df.period_d.isna() & ~df.has_accel_solution).sum()}")
    print(df.orbit_type.value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()

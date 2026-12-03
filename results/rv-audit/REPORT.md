# Gaia DR4 astrometric candidates vs archival RVs: audit stopped at kill check K2

*Branch `claude/dr4-rv-audit-5d1a2e`. Local commit only, not pushed. 2026-12-03.*

## Summary for Jon

- **The audit is KILLED at K2.** Of DR4's 8,225 astrometric exoplanet/BD candidates (Gaia-ASOI),
  **13** have enough public archival RVs to test their Gaia orbit. The brief's limit is 20.
  - The shortfall is not an artefact of the K1 cuts. Using only cuts that can be verified in the
    DR4 tables themselves, 14 pass.
  - Without any K1 cuts, 58 pass. Most of those are known RV planets that DPAC already fitted
    jointly with the same archives.
- **K1 found a partial scoop.** DPAC has already fitted DR4 epoch astrometry jointly with ground
  RVs for 572 known RV systems, using HARPS-RVBank, the California Legacy Survey (HIRES),
  CARMENES DR1 and the SOPHIE archive: the same archives this audit planned to use. The results
  are public in `gaiadr4.rv_constrained_single_systems`, `rv_constrained_multiple_systems` and
  `rv_combined_orbital_solutions`. 93 ASOI candidates are in those tables.
- **K3 was not run, and PLAN.md was not written.** The brief says to stop at a failed kill check.
  No orbit was fitted, no DR4 epoch astrometry was downloaded, and no verdict label was assigned
  to any star.
- **One descriptive observation, not a verdict.** Four of the 13 stars have short-period DPAC
  `OrbitalAlternative` solutions (P = 1.6–76 d) that predict K = 0.56–5.7 km/s. Their archival RVs
  scatter by only 1–6 m/s: GJ 327, HIP 24284, HD 52711 and GJ 275 (table below). That pattern
  looks inconsistent, but it was not tested by the planned method.
- **Pushing or any other next step is your call.**

## Gate

- The release-day post chain's null-calibration step failed with an ESA TAP 429, and
  `post_status.json` showed `calibrate_null_real: 1`.
- The parent session replaced the gate twice while it reran the calibration. The gate opened on
  2026-12-03 at 13:34 ET:
  - `results/thresholds_real.csv` was written at 13:27:55 ET, after the 10:00 ET cutoff;
  - `pgrep -f calibrate_null_real` returned nothing.
- History: shared notes, `rv_audit_gate_blocked.md`.

## Inputs

All inputs were fetched anonymously on 2026-12-03. Raw files are under `data/raw/rv_audit/`,
which git ignores; the scripts re-download them.

| Input | How | Rows |
|---|---|---|
| `gaiadr4.gaia_exoplanet_candidates` | ESA TAP sync (anonymous worked) | 9,595 rows, of which 8,225 Gaia-ASOI |
| `nss_two_body_orbit`, `nss_masses`, `nss_acceleration_astro`, `gaia_source` for the ASOI sources | ESA TAP sync joins | 9,206 / 7,458 / 989 / 8,225 |
| `rv_constrained_single_systems`, `rv_constrained_multiple_systems`, `rv_combined_orbital_solutions` | ESA TAP sync | 546 / 165 / 163 rows |
| HARPS RVBank v2 (Perdelwitz+2024, VizieR J/A+A/683/A125, RVs corrected 20-Apr-2026) | VizieR CfA mirror (Strasbourg returned 404 that day) | 3,612 stars |
| HARPS RVBank v1 (Trifonov+2020, J/A+A/636/A74) | same | 2,912 stars |
| HIRES (Butler+2017, J/AJ/153/208; RVs corrected by Tal-Or+2019, J/MNRAS/484/L8) | same | 1,638 stars |
| CARMENES DR1 (Ribas+2023, J/A+A/670/A139; per-star SERVAL RVs from the SVO DR1 public page) | VizieR + SVO | 361 stars |
| SOPHIE / ELODIE (OHP) | **not reachable.** HTTP 403: "public data archive ... temporarily unavailable ... new archive early 2027"; requests by email only | — |

The adopted DR4 orbit for each candidate and its predicted K come from
`scripts/rv_audit/build_candidates.py`, which writes `candidates.csv`. Of the candidates:
- 7,045 have a DR4 two-body orbit;
- 700 have an acceleration solution only;
- 480 have neither: DR3-only or "OrbitalAlternativeMultiple" entries.

## K1: scoop

Scripts and files: `scripts/rv_audit/k1k2_counts.py`, `notes/rv_audit/k1_scoop.md`,
`notes/rv_audit/k1_droplist.csv`. Output: `k1_cuts.csv`.

- **Literature search** (by a subagent; sources and access results are in `k1_scoop.md`):
  - DPAC DR4 exoplanet papers: Sahlmann+ (arXiv:2612.02820) and Ségransan+ (A&A, Table 7).
  - The ESA DR4 papers and exoplanet pages, and the ESA page on auxiliary ground-based RVs.
  - arXiv since 2026-12-02 for Gaia DR4 together with RV / HARPS / HIRES / CARMENES / SOPHIE.
  - The NASA Exoplanet Archive.
- **Result:** no paper since the release RV-tests individual DR4 ASOI candidates.
  - DPAC's joint RV + astrometry tables cover the known-planet overlap.
  - One RV-refuted SB2 is not flagged in the DR4 table: Gaia-ASOI-01241 = HD 275921, from
    Barbato+2026, A&A 712 A213.
- **Not reached:** the DR4 *Exoplanet Candidate Catalogue* paper (Sozzetti+). Its only link is an
  ESA SharePoint folder that needs a Microsoft login, so it was skipped. It should say how
  Gaia-7/8/9 were confirmed and where the DR4-new SB2 flags come from. ADS was not used, because
  its API needs a token.
- **Cuts.** 155 of the 8,225 candidates are dropped and 8,070 remain. A candidate can have
  several reasons:

  | Reason | Count |
  |---|---|
  | in DPAC's RV-constrained tables | 93 |
  | DPAC comment flags a false positive (SB2, SB2?, SB1, SPURIOUS, SIB, DIB) | 33 |
  | Gaia-N confirmed | 12 |
  | literature drop list (union of all reasons) | 155 |

## K2: archive overlap → KILL

Files: `scripts/rv_audit/k2_crossmatch.py`, `scripts/rv_audit/fetch_rvs.py`,
`scripts/rv_audit/k1k2_counts.py`. Outputs: `k2_matches.csv`, `k2_rv_stats.csv`,
`k2_summary.json`.

**Matching rules:**
- Positional match within 5″, after propagating the DR4 proper motion to epochs 2000.0 and
  2016.0.
- Median separation 0.006″; the largest is 3.7″ (HD 13513A, whose orbit is a binary component).
- N_RV counts distinct nights across all archives. HARPS uses RVBank v2 when available, else v1,
  never both.
- **Pass** = N_RV ≥ 8 AND (span ≥ 0.5 P_Gaia OR K_pred ≥ 3 × median RV error).
  - K_pred assumes a dark companion: a1 = a0 / parallax.
  - Candidates with an acceleration solution only have no P or K and cannot pass.

| | HARPS v2 | HARPS v1 | HIRES | CARMENES DR1 | Any |
|---|---|---|---|---|---|
| Candidates matched (all 8,225) | 62 | 63 | 37 | 8 | 100 |
| Matched after K1 | 17 | 4 | 8 | 3 | 30 |
| … of which with a DR4 orbit | | | | | 20 |
| … with ≥ 8 RV nights | | | | | 19 |
| **Pass K2** | 5 | 2 | 5 | 3 | **13** (< 20 → **KILL**) |

Robustness:
- With only DR4-table-verifiable K1 cuts (no literature list), 14 pass.
- With no K1 cuts at all, 58 pass.
- One CARMENES star (J05084-210) has no SERVAL RV file in DR1 and counts as 0 RVs.
- SOPHIE/ELODIE could not be checked.

**The 13 passing candidates.** The RV rms is descriptive only. It is the scatter after removing
each archive's median, not a fit or a verdict.

| Candidate | Star | Archive(s) | N_RV | Span [d] | Median σ [m/s] | RV rms [m/s] | P_Gaia [d] | K_pred [m/s] | M2 [M_J] (DPAC) | DR4 solution |
|---|---|---|---|---|---|---|---|---|---|---|
| Gaia-ASOI-06876 | GJ 327 | HARPS v2 | 49 | 6425 | 1.3 | 5.6 | 1.62 | 5701 | 26.2 | OrbitalAlternative |
| Gaia-ASOI-06645 | HIP 24284 / J05127+196 | HIRES, CARMENES | 73 | 6298 | 1.7 | 3.7 | 1.72 | 4642 | 14.0 | OrbitalAlternative |
| Gaia-ASOI-06775 | HD 52711 | HIRES | 78 | 6364 | 1.6 | 4.2 | 1.91 | 3862 | 25.2 | OrbitalAlternative |
| Gaia-ASOI-00837 | GJ 275 | HARPS v2 | 164 | 5301 | 0.9 | 1.2 | 76.3 | 557 | 18.3 | OrbitalAlternative |
| Gaia-ASOI-08078 | HD 19522 | HIRES | 11 | 2123 | 1.6 | 222 | 18.7 | 1008 | 10.9 | SB1 |
| Gaia-ASOI-04510 | HD 9065 | HARPS v1 | 9 | 8 | 4.2 | 858 | 1871 | 114 | 9.1 | Orbital |
| Gaia-ASOI-05668 | HD 50445 | HARPS v1 | 16 | 1398 | 5.4 | 1146 | 1363 | 133 | 10.0 | Orbital |
| Gaia-ASOI-04593 | HD 13513A | HARPS v2 | 13 | 6582 | 5.8 | 6809 | 1781 | 59 | 1.0 | Orbital |
| Gaia-ASOI-03526 | GJ 3376 / HD 40397 | HARPS v2, HIRES | 106 | 6806 | 1.1 | 34.6 | 1623 | 64 | 1.9 | OrbitalPoorlyConstrained |
| Gaia-ASOI-03238 | HD 223340 | HARPS v2 | 9 | 868 | 1.5 | 13.7 | 1764 | 38 | 2.0 | Orbital |
| Gaia-ASOI-02580 | HD 180161 | HIRES | 14 | 4077 | 1.3 | 7.1 | 1905 | 14 | 0.63 | OrbitalPoorlyConstrained |
| Gaia-ASOI-03073 | J01339-176 | CARMENES | 28 | 1523 | 1.8 | 12.0 | 1335 | 14 | 0.28 | Orbital |
| Gaia-ASOI-06577 | J09003+218 | CARMENES | 25 | 1793 | 20.5 | 35.3 | 1985 | 14 | 0.12 | OrbitalAlternative |

M2 is DPAC's `nss_masses.m2`, or `m2_lower` (the dark-companion value) when `m2` is null.

## K3: pipeline check

**Not run**, because K2 killed the audit first. Preparation that is ready:
- `orbitize` 4.0.0 is installed in this worktree's `.venv`, which is git-ignored and separate
  from the main checkout's venv. It has a `gaia` module and a `simulate_dr4` module.
- Caution for any later fit: the WD session found that bounded Powell in
  `companions/search.py::search_orbit_ml` can end below its own grid start (shared notes,
  `BUG_search_orbit_ml_powell.md`). Joint fits built on it would need that guard.

## What this audit did NOT check

- No new RVs, and no SOPHIE/ELODIE (archive offline).
- Archive systematics were not modelled: HARPS fibre change, HIRES zero points, CARMENES
  nightly zero points.
- No SB2/CCF inspection.
- No Gaia DR4 epoch RVs. They exist for G_RVS ≤ 14 and would give a far larger overlap than
  ground archives. Bashi+ (arXiv:2612.02782) already measures RV amplitudes from RVS spectra for
  over 500k astrometric binaries, so that idea needs its own scoop check first.
- Candidates with an acceleration solution only (700) cannot be tested by the K2 rule.
- The 17 RV-tested DR3 candidates missing from the DR4 table were not position-matched to DR4
  ids, because they are not in the candidate table being audited.

## Who could independently re-check

Nothing reached a verdict, so there is nothing to re-check. The data owners for the stars above
are listed for completeness; any contact is Jon's decision:
- the HARPS-RVBank team (Trifonov; Perdelwitz);
- the California Legacy Survey / HIRES team (Butler; Rosenthal);
- the CARMENES consortium.
- The CLS-Gaia series (arXiv:2611.40217, a forecast of joint CLS RVs + DR4 for about 80 known
  planets) is working the same niche.

## Citation and acknowledgment terms

Check the exact wording on each source before any use.
- **Gaia DR4:** Gaia Collaboration DR4 summary paper(s), plus the standard ESA/Gaia/DPAC
  acknowledgment from the Gaia archive "credits" page.
- **HARPS RVBank:** cite Trifonov et al. 2020 (A&A 636, A74) and Perdelwitz et al. 2024
  (A&A 683, A125). The data are ESO HARPS archive data: use the ESO Science Archive
  acknowledgment, with programme IDs.
- **HIRES:** cite Butler et al. 2017 (AJ 153, 208) and Tal-Or et al. 2019 (MNRAS 484, L8). Use the
  W. M. Keck Observatory acknowledgment, including the Maunakea statement.
- **CARMENES DR1:** cite Ribas et al. 2023 (A&A 670, A139). The SVO DR1 page asks for an
  acknowledgment of the Spanish Virtual Observatory project (svo.cab.inta-csic.es).
- **VizieR:** cite Ochsenbein et al. 2000 and acknowledge CDS.
- **DPAC RV-constrained tables:** cite the DR4 papers that describe them. The Pinamonti et al.
  RV-constrained processing paper is listed as "expected 2027".

## Files

- `scripts/rv_audit/`: `build_candidates.py`, `k2_crossmatch.py`, `fetch_rvs.py`,
  `k1k2_counts.py`. Run them in that order with `.venv/bin/python`.
- `results/rv-audit/`: `candidates.csv`, `k1_cuts.csv`, `k2_matches.csv`, `k2_rv_stats.csv`,
  `k2_summary.json`, and this report.
- `notes/rv_audit/`: `k1_scoop.md`, `k1_droplist.csv`.

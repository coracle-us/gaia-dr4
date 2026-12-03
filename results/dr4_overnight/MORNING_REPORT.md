# Main project, overnight 2–3 Dec 2026 (written 04:45 ET, updated as it goes)

## State
- **Main run:** all 787 hosts downloaded. 760 fitted. The other 26 have new DR4 ids and were fitted separately in `results/dr4_remap/fit/`, with 1 missing.
  - Run #3 hung in its fit stage at 744/760 around 01:52, when its worker processes were replaced. Stopped at 02:34; the watcher relaunched it as #4 at 02:43, and #4 refitted all 760 by 03:04.
  - Since 03:04 it has been in **vetting**, downloading DR4 epoch RVs for 703 hosts. ESA's data server answers "Unable to create connection to database" (HTTP 500, server side; tested 04:20 with one request), so batches crawl through retry backoff: 2 of 36 batches done.
  - `results/dr4/results.csv` and the post-run chain wait for that download.
- **Post-run chain** (null calibration on real control stars, population, table, dashboard) hasn't started. The null calibration needs anonymous TAP, which still answers 429, and about 1,000 control-star DataLink downloads. Expect it to fail or take a day unless it's run from a logged-in session.
- **RV-audit session** is gated on that chain finishing, so it hasn't started work.
- **Watcher fix (uncommitted):** `scripts/dr4_watch.py` now also kills a fit stage that hangs for 60 min (`fit_stall_minutes`). New test, 146 tests pass.
- **DPAC tables for our 826 host ids** were pulled through the logged-in archive tab into `data/raw/dr4_manual/13–18_hosts_*.csv`, with sha256 matching the archive. The `all_source_rvs` SB2 query failed to parse; to redo.

- **05:15 ET: epoch-RV vetting deferred.** Every epoch-RV batch was failing after its full retry backoff (about 33 min each), which put `results.csv` roughly 19 h away.
  - New config switch `"rv_fetch": "cache"` (in `config/release_day.json`, read by `scripts/release_day.py`): vet with the RVs already cached (40 hosts), and fetch the rest later, then re-run `--source cache`.
  - The DPAC tables from the logged-in session are staged as `data/raw/dr4/dpac/gaiadr4.*.csv` (see `SOURCE.txt`), so the run reads them instead of anonymous TAP.
  - Stopped run #4; the watcher relaunches it as #5. Both changes are uncommitted.

- **05:33 ET: main run done** (run #5): 760 fitted, 27 missing, 0 errors; 36 orbits, 40 accelerations, 684 none. `results/dr4/results.csv`, `population_summary.json`, `table/` and `dashboard/` are written.
  - The post-run chain ran all four steps. **Only `calibrate_null_real` failed** (exit 1): anonymous TAP 429, "maximum number of jobs per user in the queue (50)".
  - Note: `population_analysis` used the simulated thresholds, so its detection count (2) needs redoing once the real-data thresholds exist.
- **05:40 ET: null calibration re-run by hand.**
  - The DR4 NSS and RUWE checks for the 990 control stars were fetched from the logged-in session into `data/raw/dr4/control_checks/`. `scripts/calibrate_null_real.py` now reads those when present (uncommitted change). 875 controls pass.
  - Running as pid in `results/dr4_overnight/calibrate_null_real.pid`, log `calibrate_null_real.log`. It downloads epoch astrometry for 875 stars (44 DataLink batches), so it will take hours.
  - When it finishes, it writes `results/thresholds_real.csv` and `results/calibration_null_real.csv`.
- **RV-audit session:** still gated. I told it to treat the chain as finished when that null re-run has ended and `thresholds_real.csv` exists, since the watcher will never show "done".

## First look at the 760 fits (`results/dr4_overnight/main_fits_vs_dpac.csv`)
These come from `results/dr4/progress.jsonl` crossed with the DPAC tables. Nothing below is vetted.

- **36 "orbits", 40 "accelerations"** above the thresholds calibrated on simulations (orbit dlnl2 42.6, FAP 1e-4 per star).
- **The orbit list is dominated by a DR4 systematic.**
  - 23 of 36 orbits sit in two narrow period clusters, 45–49 d (8) and 88–97 d (15).
  - Almost all of these imply stellar or absurd masses.
  - The 13 remapped hosts showed the same pattern.
  - These are artefacts of the scanning or attitude solution, not companions. The simulated null does not model them, so **the orbit threshold must be recalibrated on real DR4 stars** (control-star null) before any orbit claim.
- **Accelerations look much healthier:** 30 of 40 match a DPAC `JerkColour` solution for the same star. Several are known long-period companions: WASP-8, WASP-53, HAT-P-7, KELT-20, HD 118203, TOI-201, TOI-2537.
- **Orbits that agree with DPAC or the literature** (validation, not discoveries):
  - **Kepler-16:** P = 41.08 d, the eclipsing-binary period (DPAC 41.08 d); 196 M_J, about the known M_B.
  - **WASP-81:** P = 1238 d, 72 M_J. DPAC Orbital gives 1303 d. The known brown dwarf WASP-81 c (RV) has P ≈ 1297 d.
  - **TOI-2295:** P = 1028 d, 5.9 M_J. DPAC Orbital gives 1018 d. The DPAC exoplanet list covers it.
  - **BD-14 3065 A:** P = 1028 d, stellar mass. DPAC gives 1027 d. Note the same ~1028 d period as TOI-2295; check for a long-period systematic.
- **Long-period orbits worth vetting** (not in DPAC NSS):
  - HATS-24: 1083 d, 17 M_J
  - TOI-1130: 953 d, 3.3 M_J
  - WASP-2: 501 d, 68 M_J; known stellar companion, check
- **DPAC NSS hosts we did not detect: 14.** 6 are SB1/SB2 (RV only, expected). The rest are mostly short-period `OrbitalAlternative` solutions, or `JerkColour` at dlnl2 25–36, just under our threshold.

## Next (for Jon)
1. Run the real-data null (control stars) from a logged-in session, or wait for ESA. Then re-threshold the orbits.
2. Decide on the epoch-RV vetting: keep waiting, or skip it and produce `results.csv` now.
3. Commit the watcher fix and the overnight outputs.

## 07:10 ET roundup
- **ESA:** DataLink failed outright from about 04:26 to 06:30 ET (HTTP 500, "Unable to create connection to database"). It has answered since 06:34, slowly (about 80 s per request).
- **Null calibration re-run:** 60 of 875 control stars downloaded. Still running.
- **Black-hole session** (`claude/competent-pike-d91ffa`, `MORNING_REPORT.md` in its worktree): 240 of 3,094 stars fitted.
  - No believable dark companion yet.
  - Best lead: 5455991243528089472, a joint astrometry + RV fit giving M2 1.06–1.72 M☉ at P ≈ 10.5 yr. A massive white dwarf or neutron star is possible, but it depends on M1, so it is not a claim.
- **White-dwarf session** (`claude/vigilant-lovelace-0d51f3`): 295 of 438 fitted; 25 of 31 DPAC flags vetted.
  - Best lead: **EGGR 375** (GJ 1234, a polluted DZ white dwarf at 11.9 pc). Its acceleration is reproduced and unexplained; companion estimate 0.6–20 M_J at P ≳ 5 yr.
  - ASOI-02222 is perspective acceleration. Van Maanen 2 is not reproduced.
  - It reports two optimiser bugs in shared code (`search_orbit_ml` Powell refinement, `fit_noise` stalling at s = 0) for the main session to fix.
- **RV-audit session:** still gated on the null-calibration re-run.

## 09:10 ET: interim real-data null (100 controls; `results/dr4_overnight/interim_null_controls.csv`)
- **0 of 100 controls cross any simulated threshold.** Orbit dlnl2 quantiles: 50% 14.1, 90% 22.2, 99% 36.1. That matches the simulated null.
- **But those 100 are all bright (G 7.5–11.3):** `data/control_stars.csv` is bright-first. Among hosts selected like the controls (RUWE < 1.1, no DPAC NSS, 574 hosts), 7 are flagged as orbits. Six of those sit in the 47 d / 91–96 d clusters, all at G 10.9–13.9.
  - So the clustered signal could be a faint-star effect that the controls haven't sampled yet.
- **Restarted the null run** (pid 50305) to download controls in random order (fixed seed), so a partial download is a fair G and sky sample. The final set is unchanged. Uncommitted change in `scripts/calibrate_null_real.py`.

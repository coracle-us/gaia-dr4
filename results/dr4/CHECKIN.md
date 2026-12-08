# DR4 check-in: candidates and vetting to-dos

Written 2026-12-03 06:18 ET (11:18 UTC) by the scheduled check-in. **Nothing here is a detection.** Candidates stay candidates until CLAUDE.md §5 vetting is done by hand. See also `results/dr4_overnight/MORNING_REPORT.md` (overnight session, same run).

## Run

- Watcher stage `done` (`results/dr4_watch/state.json`). Run #5, commit a6c0b5e plus uncommitted changes to `config/release_day.json`, `scripts/release_day.py`, `scripts/dr4_watch.py`, `scripts/calibrate_null_real.py`.
- `results/dr4/run_summary.json`: 787 hosts, 760 fitted, 27 without epoch data, 0 errors; 36 orbit, 40 acceleration, 684 none. Thresholds used: orbit 42.57, acc7 21.67, acc9 27.08 (`results/thresholds.csv`, simulated null).
- 26 of the 27 missing hosts have new DR4 source ids and were fitted separately in `results/dr4_remap/fit/results.csv` (listed below); they are not in `results/dr4/results.csv`, the table or the population numbers. The 27th is Kepler-725.
- Post-run chain (`results/dr4_watch/post.log`): `calibrate_null_real` failed (exit 1, TAP `Error 429`, anonymous job queue full at 50); `population_analysis`, `make_table`, `dashboard` exited 0.
- DPAC cross-match inside the run failed: `WARNING: DPAC NSS cross-match failed: 'nss_solution_type'` (`results/dr4_watch/release_day.log` line 47). The DR4 NSS tables staged in `data/raw/dr4/dpac/` name the column `solution_type`; `companions/vetting.py` line 33 reads `nss_solution_type`. This is a code change, so it was left alone. `results.csv` therefore has no `dpac_solutions` column; DPAC matches below come from `results/dr4_overnight/main_fits_vs_dpac.csv`.
- SB2 indicator failed too: `WARNING: DR4 RV summary (SB2 indicator) failed: Error 429` (same log, line 48). No `fraction_double_lined` column.
- Epoch RVs: `rv_fetch` is `cache` in the config. `gaia_rv_n` > 0 for 6 of 760 hosts; `results/dr4/named_rv.csv` has n = 0 on every row. The epoch-RV check is pending for every candidate.

## (a) Thresholds: real-data null vs simulated

`results/thresholds_real.csv` does not exist, so there is nothing to compare yet. A hand-started re-run (pid 21715, `results/dr4_overnight/calibrate_null_real.log`) was still alive at 06:15 ET; all 5 completed DataLink batch attempts returned HTTP 500 ("Unable to create connection to database"), and a sixth was in flight. No thresholds were changed.

## (b) Orbit candidates (36)

Period pile-up: 8 at 45–49 d and 15 at 88–97 d, i.e. 23 of 36. 12 have e ≥ 0.9; 2 of 36 are `stability_confirmed`. The simulated null gave 0 false positives on 781 hosts in the dry run, so this pile-up says the orbit threshold does not hold on real DR4 data.

| Host | G | d (pc) | RUWE | dlnl2 | P (d) | e | mass p50 (M_J) | DPAC | Flags | To do |
|---|---|---|---|---|---|---|---|---|---|---|
| Kepler-16 | 11.74 | 75 | 2.62 | 395.2 | 41.1 | 0.15 | 196 | AstroSpectroSB1,OrbitalAlternative | twin_excluded_lit_rv, stellar_companion_check, stellar_mass, stability_not_confirmed | RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; inspect residuals (stability not confirmed); DPAC AstroSpectroSB1,OrbitalAlternative (P = 41.1 d): compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| BD-14 3065 A | 10.92 | 559 | 3.51 | 331.5 | 1027.9 | 0.32 | 443 | OrbitalAlternative | impostor_not_excluded, stellar_companion_check, stellar_mass, stability_not_confirmed | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; inspect residuals (stability not confirmed); DPAC OrbitalAlternative (P = 1027.3 d): compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-81 | 12.32 | 399 | 1.09 | 179.1 | 1238.3 | 0.61 | 70.4 | Orbital,OrbitalAlternative | impostor_not_excluded, brown_dwarf_mass, stability_not_confirmed | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; brown-dwarf mass: report as that class; inspect residuals (stability not confirmed); DPAC Orbital,OrbitalAlternative (P = 1303.4 d): compare and cite; known RV companion: joint astrometry + RV fit, tension statistic; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-5386 A | 11.76 | 383 | 1.92 | 162.4 | 91.3 | 0.30 | 1.03e+03 | – | impostor_not_excluded, stellar_companion_check, stellar_mass, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| Kepler-723 | 15.20 | 1316 | 3.90 | 160.0 | 96.2 | 0.75 | 3.92e+06 | – | impostor_not_excluded, stellar_companion_check, stellar_mass, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| KOI-1257 | 14.67 | 2579 | 13.12 | 137.6 | 96.1 | 0.41 | 3.73e+06 | – | impostor_not_excluded, stellar_companion_check, stellar_mass, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-2202 | 12.75 | 236 | 1.67 | 137.1 | 46.6 | 0.53 | 317 | – | twin_excluded_lit_rv, stellar_companion_check, stellar_mass, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| CoRoT-26 | 15.47 | 3369 | 5.44 | 117.4 | 47.0 | 0.52 | 1.05e-09 | – | impostor_not_excluded, stellar_companion_check, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| KOI-319 | 12.11 | 639 | 0.97 | 105.0 | 96.0 | 0.95 | 242 | – | impostor_not_excluded, stellar_mass, high_e_check, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; stellar mass: not a planet; e > 0.8: inspect transit-level residuals; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| OGLE-TR-211 | 15.06 | 1762 | 1.78 | 103.3 | 95.9 | 0.49 | 8.94e+04 | – | impostor_not_excluded, stellar_companion_check, stellar_mass, stability_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-2981 | 13.18 | 523 | 1.22 | 95.7 | 63.0 | 0.95 | 747 | – | impostor_not_excluded, stellar_mass, high_e_check, stability_not_confirmed | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; stellar mass: not a planet; e > 0.8: inspect transit-level residuals; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| TIC 301328232 | 9.39 | 178 | 1.24 | 93.6 | 73.3 | 0.63 | 103 | OrbitalAlternative | impostor_not_excluded, stellar_mass, stability_not_confirmed | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; stellar mass: not a planet; inspect residuals (stability not confirmed); DPAC OrbitalAlternative (P = 73.0 d): compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-159 | 10.86 | 347 | 0.97 | 92.6 | 91.7 | 0.95 | 534 | – | impostor_not_excluded, stellar_mass, high_e_check, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; stellar mass: not a planet; e > 0.8: inspect transit-level residuals; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-135 | 13.00 | 298 | 1.15 | 88.4 | 47.1 | 0.87 | 374 | – | twin_excluded_lit_rv, stellar_mass, high_e_check, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; stellar mass: not a planet; e > 0.8: inspect transit-level residuals; inspect residuals (stability not confirmed); Gaia epoch RVs n=51, variable=False; independent re-derivation |
| HAT-P-53 | 13.51 | 672 | 1.51 | 88.2 | 91.4 | 0.23 | 865 | – | impostor_not_excluded, stellar_companion_check, stellar_mass, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-4504 | 13.12 | 337 | 1.12 | 87.1 | 48.2 | 0.75 | 212 | – | impostor_not_excluded, stellar_mass, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; stellar mass: not a planet; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-5688 A | 15.31 | 226 | 1.38 | 85.9 | 46.6 | 0.57 | 344 | – | impostor_not_excluded, stellar_mass, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; stellar mass: not a planet; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-89 | 12.98 | 285 | 1.32 | 85.6 | 91.5 | 0.68 | 126 | – | twin_excluded_lit_rv, stellar_mass, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; stellar mass: not a planet; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| Gaia-1 | 12.99 | 364 | 1.05 | 83.2 | 47.3 | 0.67 | 657 | – | impostor_not_excluded, stellar_mass, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; stellar mass: not a planet; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| HATS-24 | 12.68 | 517 | 0.96 | 79.1 | 1082.9 | 0.95 | 16.3 | – | impostor_not_excluded, brown_dwarf_mass, high_e_check, stability_not_confirmed | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; brown-dwarf mass: report as that class; e > 0.8: inspect transit-level residuals; inspect residuals (stability not confirmed); Gaia epoch RVs n=79, variable=True; independent re-derivation |
| Kepler-38 | 13.90 | 1134 | 1.03 | 74.9 | 91.7 | 0.54 | 536 | – | impostor_not_excluded, stellar_mass, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; stellar mass: not a planet; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-72 | 10.85 | 415 | 1.62 | 73.8 | 47.9 | 0.81 | 787 | – | impostor_not_excluded, stellar_companion_check, stellar_mass, high_e_check, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; e > 0.8: inspect transit-level residuals; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-1130 | 10.90 | 58 | 1.14 | 72.6 | 953.2 | 0.38 | 3.36 | – | twin_excluded_lit_rv, stability_not_confirmed | inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| HATS-26 | 12.83 | 822 | 0.90 | 69.3 | 95.3 | 0.95 | 266 | – | impostor_not_excluded, stellar_companion_check, stellar_mass, high_e_check, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; e > 0.8: inspect transit-level residuals; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| Qatar-3 | 12.81 | 624 | 1.43 | 68.0 | 180.4 | 0.95 | 1.01e+03 | – | impostor_not_excluded, stellar_companion_check, stellar_mass, high_e_check, stability_not_confirmed | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; e > 0.8: inspect transit-level residuals; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-4794 | 12.44 | 549 | 1.24 | 66.8 | 76.5 | 0.68 | 447 | – | impostor_not_excluded, stellar_mass, stability_not_confirmed | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; stellar mass: not a planet; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-3523 A | 12.50 | 604 | 2.83 | 61.4 | 91.5 | 0.95 | 5.1e+03 | – | impostor_not_excluded, stellar_companion_check, stellar_mass, high_e_check, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; e > 0.8: inspect transit-level residuals; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-2295 | 9.47 | 126 | 0.92 | 60.3 | 1027.7 | 0.37 | 5.48 | Orbital,OrbitalAlternative | twin_excluded_lit_rv, stability_not_confirmed | inspect residuals (stability not confirmed); DPAC Orbital,OrbitalAlternative (P = 1018.1 d): compare and cite; known RV companion: joint astrometry + RV fit, tension statistic; epoch-RV check pending (RVs not fetched); independent re-derivation |
| NGTS-8 | 13.49 | 424 | 1.12 | 52.7 | 90.6 | 0.77 | 130 | – | impostor_not_excluded, stellar_mass, marginal, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; stellar mass: not a planet; marginal (dlnl2 < 1.25 × threshold): candidate only; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-2589 | 11.20 | 199 | 1.17 | 50.1 | 91.6 | 0.78 | 103 | – | twin_excluded_lit_rv, stellar_mass, marginal, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; stellar mass: not a planet; marginal (dlnl2 < 1.25 × threshold): candidate only; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-892 | 11.34 | 331 | 1.04 | 49.1 | 96.1 | 0.64 | 96.7 | – | impostor_not_excluded, stellar_mass, marginal, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; stellar mass: not a planet; marginal (dlnl2 < 1.25 × threshold): candidate only; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-4034 | 13.10 | 750 | 0.97 | 49.0 | 48.1 | 0.92 | 496 | JerkColour | impostor_not_excluded, stellar_mass, high_e_check, marginal, stability_not_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; stellar mass: not a planet; e > 0.8: inspect transit-level residuals; marginal (dlnl2 < 1.25 × threshold): candidate only; inspect residuals (stability not confirmed); DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-2 | 11.57 | 151 | 1.57 | 48.0 | 501.2 | 0.92 | 45.5 | – | twin_excluded_lit_rv, stellar_companion_check, brown_dwarf_mass, high_e_check, marginal, stability_not_confirmed | RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; brown-dwarf mass: report as that class; e > 0.8: inspect transit-level residuals; marginal (dlnl2 < 1.25 × threshold): candidate only; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| HATS-15 | 14.64 | 1098 | 2.34 | 44.6 | 183.0 | 0.95 | 1.12e+04 | – | impostor_not_excluded, stellar_companion_check, stellar_mass, high_e_check, marginal, stability_not_confirmed | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; e > 0.8: inspect transit-level residuals; marginal (dlnl2 < 1.25 × threshold): candidate only; inspect residuals (stability not confirmed); epoch-RV check pending (RVs not fetched); independent re-derivation |
| NGTS-10 | 14.31 | 258 | 12.33 | 44.5 | 271.6 | 0.95 | 459 | – | twin_excluded_lit_rv, stellar_companion_check, stellar_mass, high_e_check, marginal, stability_not_confirmed | RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; stellar mass: not a planet; e > 0.8: inspect transit-level residuals; marginal (dlnl2 < 1.25 × threshold): candidate only; inspect residuals (stability not confirmed); Gaia epoch RVs n=6, variable=True; independent re-derivation |
| TOI-2152 | 11.24 | 317 | 1.12 | 44.1 | 88.6 | 0.95 | 130 | – | impostor_not_excluded, stellar_mass, high_e_check, marginal, stability_confirmed | **period in the 45–49 d / 88–97 d cluster: treat as DR4 systematic until the real-data null says otherwise**; no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; stellar mass: not a planet; e > 0.8: inspect transit-level residuals; marginal (dlnl2 < 1.25 × threshold): candidate only; epoch-RV check pending (RVs not fetched); independent re-derivation |

## (b) Acceleration candidates (40)

DPAC match for 34 of 40 (30 `JerkColour`).

| Host | G | d (pc) | RUWE | dlnl2 orbit | acc7 | acc9 | DPAC | Flags | To do |
|---|---|---|---|---|---|---|---|---|---|
| TOI-201 | 8.95 | 112 | 1.10 | 194.7 | 127.1 | 185.3 | JerkColour | twin_excluded_lit_rv, stellar_companion_check | RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; DPAC JerkColour: compare and cite; known RV companion: joint astrometry + RV fit, tension statistic; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-559 | 10.98 | 232 | 1.11 | 113.4 | 138.2 | 182.5 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-1408 | 9.20 | 139 | 0.88 | 143.2 | 140.4 | 145.9 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-4201 | 14.48 | 188 | 0.92 | 132.9 | 114.7 | 128.1 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-8 | 9.62 | 90 | 1.05 | 126.0 | 62.5 | 125.7 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; known RV companion: joint astrometry + RV fit, tension statistic; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-677 | 9.67 | 142 | 0.88 | 154.6 | 102.9 | 116.1 | OrbitalAlternative,OrbitalPoorlyConstrained | twin_excluded_lit_rv | DPAC OrbitalAlternative,OrbitalPoorlyConstrained (P = 1503.6 d): compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-132 | 11.75 | 123 | 1.23 | 117.8 | 60.6 | 113.0 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; known RV companion: joint astrometry + RV fit, tension statistic; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-5027 | 11.33 | 205 | 1.15 | 119.8 | 100.3 | 105.2 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| HD 118203 | 7.91 | 92 | 0.96 | 72.1 | 72.5 | 85.2 | JerkColour | twin_excluded_lit_rv, stellar_companion_check | RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; DPAC JerkColour: compare and cite; known RV companion: joint astrometry + RV fit, tension statistic; epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-34 | 10.21 | 131 | 0.85 | 92.8 | 35.5 | 83.1 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; known RV companion: joint astrometry + RV fit, tension statistic; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-3362 | 10.71 | 357 | 0.93 | 75.4 | 73.1 | 75.9 | JerkColour | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-68 | 10.41 | 228 | 0.97 | 94.3 | 56.6 | 65.0 | OrbitalPoorlyConstrained | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; DPAC OrbitalPoorlyConstrained (P = 2683.4 d): compare and cite; known RV companion: joint astrometry + RV fit, tension statistic; epoch-RV check pending (RVs not fetched); independent re-derivation |
| Qatar-9 | 13.67 | 213 | 1.00 | 64.2 | 51.9 | 63.5 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| KELT-20 | 7.59 | 136 | 0.95 | 61.4 | 43.2 | 56.9 | JerkColour | twin_excluded_lit_rv, stellar_companion_check | RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-2180 | 9.02 | 116 | 0.98 | 81.3 | 56.5 | 56.6 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-2158 | 10.67 | 195 | 1.00 | 37.2 | 36.5 | 56.2 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; known RV companion: joint astrometry + RV fit, tension statistic; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-1937 A | 13.00 | 410 | 0.91 | 50.1 | 47.9 | 55.2 | JerkColour | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; DPAC JerkColour: compare and cite; Gaia epoch RVs n=29, variable=False; independent re-derivation |
| TOI-2537 | 12.72 | 181 | 1.06 | 83.9 | 11.7 | 49.1 | Orbital,OrbitalAlternative | twin_excluded_lit_rv | DPAC Orbital,OrbitalAlternative (P = 1415.7 d): compare and cite; known RV companion: joint astrometry + RV fit, tension statistic; epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-53 | 12.34 | 200 | 0.90 | 63.8 | 6.1 | 46.4 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; known RV companion: joint astrometry + RV fit, tension statistic; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-5232 | 12.16 | 610 | 0.89 | 45.1 | 44.2 | 44.9 | JerkColour | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-1268 | 10.69 | 110 | 0.85 | 33.8 | 37.4 | 41.4 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-4492 | 10.09 | 142 | 1.00 | 38.7 | 25.9 | 40.6 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-10 | 12.16 | 141 | 1.04 | 36.4 | 34.1 | 40.2 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-4377 | 11.45 | 456 | 0.95 | 37.6 | 32.9 | 35.3 | JerkColour | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-64 | 12.52 | 359 | 1.06 | 38.5 | 33.1 | 35.3 | JerkColour | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| K2-232 | 9.73 | 129 | 0.99 | 39.9 | 25.5 | 35.0 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; known RV companion: joint astrometry + RV fit, tension statistic; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-172 | 11.19 | 354 | 0.86 | 29.9 | 3.9 | 34.1 | – | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-2842 | 12.46 | 450 | 1.01 | 18.0 | 22.5 | 32.2 | JerkColour | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| HATS-41 | 12.58 | 703 | 1.03 | 33.9 | 14.9 | 30.9 | – | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-93 | 10.98 | 368 | 1.21 | 48.2 | 16.8 | 30.6 | – | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-67 | 11.91 | 188 | 0.84 | 39.1 | 24.0 | 29.9 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; known RV companion: joint astrometry + RV fit, tension statistic; epoch-RV check pending (RVs not fetched); independent re-derivation |
| HATS-22 | 13.11 | 230 | 0.87 | 19.2 | 29.8 | 29.8 | JerkColour | twin_excluded_lit_rv | DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| CoRoT-21 | 15.87 | 1694 | 2.37 | 18.4 | 12.6 | 28.0 | – | impostor_not_excluded, stellar_companion_check | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; RUWE > 1.4 or prior HGCA/PMa/NSS: known stellar companion?; epoch-RV check pending (RVs not fetched); independent re-derivation |
| WASP-46 | 12.84 | 368 | 0.97 | 27.5 | 17.8 | 27.9 | JerkColour | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; DPAC JerkColour: compare and cite; Gaia epoch RVs n=37, variable=False; independent re-derivation |
| HAT-P-7 | 10.37 | 332 | 0.98 | 39.0 | 20.6 | 27.7 | JerkColour | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| HAT-P-28 | 12.86 | 401 | 0.99 | 16.5 | 1.3 | 27.5 | – | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; epoch-RV check pending (RVs not fetched); independent re-derivation |
| HATS-63 | 13.71 | 625 | 0.95 | 27.5 | 24.5 | 26.7 | JerkColour | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-6692 | 11.58 | 308 | 0.94 | 38.5 | 26.0 | 26.4 | – | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; epoch-RV check pending (RVs not fetched); independent re-derivation |
| TOI-6016 | 11.91 | 359 | 0.92 | 27.8 | 25.9 | 26.2 | JerkColour | impostor_not_excluded | no literature RVs: DR4 SB2 table, vbroad, dM_G in results/impostor_vetting.csv; DPAC JerkColour: compare and cite; epoch-RV check pending (RVs not fetched); independent re-derivation |
| HAT-P-36 | 12.09 | 291 | 0.94 | 33.1 | 24.4 | 26.2 | OrbitalAlternative | twin_excluded_lit_rv | DPAC OrbitalAlternative (P = 13.5 d): compare and cite; Gaia epoch RVs n=50, variable=False; independent re-derivation |

## Remapped hosts above threshold (`results/dr4_remap/fit/results.csv`)

| Host | Class | dlnl2 orbit | acc9 | P (d) | mass p50 (M_J) | Flags |
|---|---|---|---|---|---|---|
| HAT-P-29 | orbit | 67.7 | 10.6 | 379.1 | 92.4 | impostor_not_excluded, stellar_mass, high_e_check, stability_not_confirmed |
| HAT-P-42 | acceleration | 44.1 | 43.0 | – | – | impostor_not_excluded |
| TOI-1855 | orbit | 49.1 | 7.5 | 184.3 | 38.2 | twin_excluded_lit_rv, stellar_mass, high_e_check, marginal, stability_not_confirmed |
| K2-238 | orbit | 47.6 | 1.5 | 394.4 | 170 | impostor_not_excluded, stellar_companion_check, stellar_mass, marginal, stability_not_confirmed |
| HAT-P-50 | orbit | 56.9 | 3.7 | 92.2 | 4.03e+03 | impostor_not_excluded, stellar_companion_check, stellar_mass, stability_not_confirmed |
| HATS-12 | acceleration | 35.2 | 27.4 | – | – | impostor_not_excluded, stellar_companion_check |
| WASP-103 | acceleration | 87.8 | 95.8 | – | – | impostor_not_excluded, stellar_companion_check |
| WASP-108 | orbit | 57.7 | 12.2 | 47.3 | 177 | impostor_not_excluded, stellar_mass, stability_not_confirmed |

Same to-dos as above; check the short-period orbits against the same period clusters.

## DPAC NSS solutions on hosts we classify `none` (14)

| Host | DPAC | DPAC P (d) | dlnl2 orbit | acc9 |
|---|---|---|---|---|
| WASP-18 | SB1 | 0.9 | 9.9 | 1.1 |
| HIP 65 A | SB1 | 1.0 | 13.0 | -18.2 |
| HAT-P-23 | SB1 | 3.1 | 11.5 | 3.6 |
| WASP-14 | SB1 | 58.8 | 8.0 | 0.6 |
| TOI-628 | OrbitalAlternative | 15.4 | 25.7 | 7.4 |
| TOI-778 | OrbitalPoorlyConstrained | 959.9 | 31.6 | 6.7 |
| TOI-3693 | OrbitalAlternative | 708.3 | 25.9 | 8.1 |
| TIC 87422071 | SB1 | 1.1 | 12.8 | 8.6 |
| KOI-12 | JerkColour | – | 36.5 | 20.4 |
| TIC 4672985 | JerkColour | – | 25.2 | 21.4 |
| TIC 172900988 Aa | SB2 | 19.7 | 11.6 | 3.0 |
| Kepler-1647 | SB1 | 0.5 | 12.3 | 5.6 |
| TIC 147035057 | AstroSpectroSB1,OrbitalAlternativeAcceleration | 37.3 | 30.4 | 17.6 |
| TIC 184895645 | OrbitalAlternative,SB1 | 72.5 | 15.1 | 6.7 |

## Known companions vs pre-registered predictions (`results/known_companion_predictions.csv`)

| Host | Comp. | Lit. mass (M_J) | Lit. P (d) | Predicted p_orbit / p_acc / p_any | Predicted median dlnl2 orbit / acc9 | Outcome | dlnl2 orbit / acc9 | Fitted P (d), mass p50 |
|---|---|---|---|---|---|---|---|---|
| CoRoT-20 | c | 17 | 1675 | 0.00 / 0.03 / 0.03 | 17.2 / 8.1 | none | 16.6 / 3.5 | – |
| HAT-P-13 | c | 14.28 | 446.3 | 0.00 / 0.00 / 0.00 | 19.0 / 3.6 | none | 13.2 / 5.8 | – |
| HAT-P-17 | c | 3.4 | 5584 | 0.12 / 0.25 / 0.25 | 19.2 / 14.7 | none | 16.7 / 1.9 | – |
| HAT-P-2 | c | 10.7 | 8500 | 0.11 / 0.25 / 0.25 | 20.5 / 11.0 | none | 15.6 / 11.2 | – |
| HAT-P-44 | c | 4 | 872.2 | 0.00 / 0.00 / 0.00 | 16.3 / 3.9 | none | 14.4 / 0.6 | – |
| HATS-59 | c | 12.7 | 1422 | 0.00 / 0.01 / 0.01 | 19.9 / 8.8 | none | 13.2 / 6.1 | – |
| HD 118203 | c | 11.79 | 5103 | 0.41 / 0.71 / 0.71 | 35.7 / 39.0 | acceleration | 72.1 / 85.2 | – |
| K2-232 | c | 5.31 | 1950 | 0.40 / 0.60 / 0.61 | 38.0 / 31.6 | acceleration | 39.9 / 35.0 | – |
| K2-99 | c | 8.4 | 522.2 | 0.00 / 0.00 / 0.00 | 14.1 / 3.7 | none | 12.7 / 2.4 | – |
| KELT-6 | c | 3.71 | 1276 | 0.00 / 0.00 / 0.00 | 16.7 / 6.2 | none | 11.0 / 1.5 | – |
| KOI-12 | c | 22 | 2500 | 0.38 / 0.61 / 0.63 | 34.8 / 32.2 | none | 36.5 / 20.4 | – |
| Kepler-419 | c | 7.3 | 675.5 | 0.00 / 0.00 / 0.00 | 15.3 / 3.5 | none | 10.3 / 7.0 | – |
| Kepler-424 | c | 6.97 | 223.3 | 0.00 / 0.00 / 0.00 | 15.8 / 3.5 | none | 15.6 / 1.9 | – |
| Kepler-432 | c | 2.43 | 406.2 | 0.00 / 0.00 / 0.00 | 15.7 / 3.4 | none | 16.4 / 14.5 | – |
| Kepler-539 | c | 2.4 | 1000 | 0.00 / 0.00 / 0.00 | 15.9 / 3.7 | none | 22.6 / 5.2 | – |
| Kepler-56 | d | 5.61 | 1002 | 0.00 / 0.00 / 0.00 | 16.3 / 3.7 | none | 19.9 / 0.6 | – |
| TIC 139270665 | c | 4.89 | 1010 | 0.01 / 0.00 / 0.01 | 18.4 / 5.1 | none | 24.6 / 1.5 | – |
| TIC 279401253 | c | 8.02 | 155.3 | 0.00 / 0.00 / 0.00 | 15.7 / 3.6 | none | 18.9 / 10.7 | – |
| TOI-201 | c | 15.7 | 2890 | 0.94 / 0.99 / 0.99 | 113.0 / 98.1 | acceleration | 194.7 / 185.3 | – |
| TOI-2158 | c | 1.62 | 414.5 | 0.00 / 0.01 / 0.01 | 16.6 / 4.2 | acceleration | 37.2 / 56.2 | – |
| TOI-2295 | c | 5.61 | 966.5 | 0.38 / 0.00 / 0.38 | 38.9 / 6.4 | orbit | 60.3 / 15.3 | 1028, 5.48 |
| TOI-2537 | c | 8.9 | 1920 | 0.99 / 1.00 / 1.00 | 80.3 / 64.5 | acceleration | 83.9 / 49.1 | – |
| TOI-375 | d | 1.402 | 297.9 | 0.01 / 0.00 / 0.01 | 16.6 / 3.5 | none | 9.7 / 4.8 | – |
| TOI-375 | c | 2.106 | 115.5 | 0.00 / 0.00 / 0.00 | 16.8 / 3.6 | none | 9.7 / 4.8 | – |
| TOI-4562 | c | 5.77 | 3990 | 0.00 / 0.00 / 0.00 | 15.9 / 5.7 | none | 18.7 / 8.8 | – |
| WASP-132 | d | 5.63 | 1741 | 0.90 / 0.96 / 0.96 | 82.4 / 69.2 | acceleration | 117.8 / 113.0 | – |
| WASP-185 | c | 3.24 | 1061 | 0.00 / 0.00 / 0.00 | 16.7 / 4.5 | none | 12.4 / 4.6 | – |
| WASP-22 | c | 4.89 | 2540 | 0.00 / 0.07 / 0.07 | 17.6 / 8.3 | none | 13.7 / 3.9 | – |
| WASP-34 | c | 5.29 | 2033 | 0.69 / 0.86 / 0.87 | 52.6 / 46.7 | acceleration | 92.8 / 83.1 | – |
| WASP-41 | c | 3.18 | 418 | 0.00 / 0.00 / 0.00 | 16.9 / 4.2 | none | 17.2 / 4.9 | – |
| WASP-47 | c | 1.1 | 578.2 | 0.00 / 0.00 / 0.00 | 13.0 / 3.3 | none | 10.7 / 6.4 | – |
| WASP-53 | c | 17.9 | 3084 | 0.64 / 0.84 / 0.85 | 56.6 / 57.8 | acceleration | 63.8 / 46.4 | – |
| WASP-67 | c | 2.88 | 2244 | 0.00 / 0.02 / 0.02 | 18.2 / 9.7 | acceleration | 39.1 / 29.9 | – |
| WASP-68 | c | 15.35 | 6211 | 0.14 / 0.23 / 0.23 | 18.8 / 9.0 | acceleration | 94.3 / 65.0 | – |
| WASP-8 | c | 26.1 | 3055 | 1.00 / 1.00 / 1.00 | 225.3 / 219.6 | acceleration | 126.0 / 125.7 | – |
| WASP-81 | c | 55.6 | 1306 | 0.99 / 0.84 / 0.99 | 99.2 / 40.1 | orbit | 179.1 / 47.1 | 1238, 70.4 |
| WASP-99 | c | 21.4 | 5795 | 0.77 / 0.90 / 0.90 | 74.3 / 82.9 | none | 32.7 / 19.3 | – |

Of 11 rows predicted with p_any ≥ 0.5, 9 are above threshold (misses: KOI-12, WASP-99). Of 26 rows with p_any < 0.5, 4 are above threshold (TOI-2158, TOI-2295, WASP-67, WASP-68).

## Named targets (`results/dr4_predictions.csv`, `results/dr4/named_rv.csv`)

| Target | Outcome | dlnl2 orbit / acc7 / acc9 | Fitted P (d), mass p50 | DPAC | Prediction |
|---|---|---|---|---|---|
| TIC 147035057 | none | 30.4 / 4.9 / 17.6 | – | AstroSpectroSB1,OrbitalAlternativeAcceleration (37.3 d) | H1 single-lined: dchi2_exp 3959 (detectable); H2 q = 0.97: 98; q ≥ 0.99: not detectable |
| TIC 159614322 | none | 25.9 / 11.2 / 13.9 | – | – | only H3 M dwarf 0.15 M_sun detectable (dchi2_exp 160 at 90 d, 403 at 180 d) |
| TIC 238606535 | none | 17.3 / 10.4 / 12.8 | – | – | only H3 M dwarf detectable (0.2 M_sun at 70 d; 0.1–0.2 M_sun at 140 d) |
| TIC 184895645 | none | 15.1 / 5.5 / 6.7 | – | OrbitalAlternative,SB1 (72.5 d) | SB1 giant + dwarf, 72.5 d: dchi2_exp 145 (detectable) |
| TIC 301328232 | orbit | 93.6 / 0.5 / 1.4 | 73.3, 103 | OrbitalAlternative (73.0 d) | SB2 two F stars, 73.245 d: q = 0.8 → 1509, q = 0.9 → 504, q = 1.0 → 0 |
| TIC 336613507 | none | 21.1 / 4.1 / 8.8 | – | – | nothing detectable at 2.2 or 4.5 d |

Epoch-RV rows in `named_rv.csv` all have n = 0 (RVs not fetched), so the RV side of every named prediction is untested.

## Population numbers (`results/dr4/population_summary.json`)

`population_analysis` counted 2 detections in 1–13 M_J, 1–4 yr (all, aligned: f = 0.074, 95% < 0.172). These use the simulated thresholds and unvetted candidates: redo after the real-data null and vetting.

## What blocks vetting

1. Real-data null (`results/thresholds_real.csv`): ESA DataLink 500s and TAP 429s.
2. DPAC column name (`solution_type` vs `nss_solution_type`) so `results.csv` carries `dpac_solutions`: code change, Jon's call.
3. Epoch RVs and the SB2 indicator: fetch when ESA recovers, then re-run `--source cache`.
4. `results/dr4/manual_vetting.csv` does not exist yet; no manual decisions recorded.

## Update 2026-12-03 08:15 ET (13:15 UTC), scheduled check-in

- Run unchanged since the 06:18 section: `results/dr4/results.csv` and `run_summary.json` are still the 05:28 ET files (760 fitted, 27 without epoch data, 0 errors; 36 orbit, 40 acceleration, 684 none). The candidate lists and vetting to-dos above stand as written. Nothing here is a detection.
- Watcher: stage `done`, heartbeat 13:15:56 UTC (`results/dr4_watch/heartbeat.txt`). Attention items unchanged: 27 hosts without epoch data after 5 launches; post-run step `calibrate_null_real` failed (`results/dr4_watch/post.log`, TAP `Error 429`).
- (a) Thresholds: `results/thresholds_real.csv` still does not exist, so there is no comparison with `results/thresholds.csv`. No thresholds were changed.
- Real-data null re-run (pid 21715, `scripts/calibrate_null_real.py --k 5 --procs 8`, `results/dr4_overnight/calibrate_null_real.log`) is alive, 2 h 40 min elapsed. The first five DataLink batches returned HTTP 500; since 11:11 UTC batches are being accepted. `data/raw/dr4/control_epoch_astrometry/manifest.json` lists 5 completed batches (20 sources each in the two inspected) against 990 control stars in `data/control_stars.csv`; 8 further batch attempts since 11:11 UTC are not in the manifest. At this rate the control fetch will not finish today.
- Commits 53544ff and 6aab435 (08:02 ET) put the overnight code/config changes and this run's results on `dr4-autorun`. This check-in changed no code, config or thresholds.

## Update 2026-12-03 10:16 ET (15:16 UTC), scheduled check-in

- Run unchanged since the 06:18 section: `results/dr4/results.csv` and `run_summary.json` are still the 05:28 ET files (787 hosts, 760 fitted, 27 without epoch data, 0 errors; 36 orbit, 40 acceleration, 684 none). Candidate lists and vetting to-dos above stand as written. Nothing here is a detection.
- Watcher: stage `done`, heartbeat 15:15:59 UTC (`results/dr4_watch/heartbeat.txt`), launchd firing. Attention items unchanged (`results/dr4_watch/state.json`): 27 hosts without epoch data after 5 launches; post-run step `calibrate_null_real` failed (TAP `Error 429`, `results/dr4_watch/post.log`).
- (a) Thresholds: `results/thresholds_real.csv` still does not exist, so there is no comparison with `results/thresholds.csv`. No thresholds were changed.
- Interim real-data null, from the other session (`results/dr4_overnight/MORNING_REPORT.md`, 09:10 ET section; `results/dr4_overnight/interim_null_controls.csv`, 100 controls): 0 of 100 cross a simulated threshold, but all 100 are bright (G 7.5–11.3), so the faint end is untested. Not a substitute for `thresholds_real.csv`.
- The null re-run is no longer running: `results/dr4_overnight/calibrate_null_real.pid` reads "stopped Thu Dec 3 09:56:06 EST 2026 (logged-in browser fetch takes over)". Commit 52cad1b (09:10 ET) changed it to fetch controls in random order. Another session is active on this, so this check-in did not restart or duplicate it.
- `results/dr4/manual_vetting.csv` still does not exist. This check-in changed no code, config or thresholds.

## Update 2026-12-03 13:16 ET (18:16 UTC), scheduled check-in

- Run unchanged since the 06:18 section: `results/dr4/results.csv` and `run_summary.json` are still the 05:28 ET files (787 hosts, 760 fitted, 27 without epoch data, 0 errors; 36 orbit, 40 acceleration, 684 none). Candidate lists and vetting to-dos above stand as written. Nothing here is a detection.
- Watcher: stage `done`, heartbeat 18:15:55 UTC (`results/dr4_watch/heartbeat.txt`), launchd firing. Attention items unchanged (`results/dr4_watch/state.json`): 27 hosts without epoch data after 5 launches; post-run step `calibrate_null_real` failed (TAP `Error 429`, `results/dr4_watch/post.log`).
- (a) Thresholds: `results/thresholds_real.csv` still does not exist, so there is no comparison with `results/thresholds.csv`. No thresholds were changed. The null re-run is still stopped (`results/dr4_overnight/calibrate_null_real.pid`: "stopped Thu Dec 3 09:56:06 EST 2026 (logged-in browser fetch takes over)"); `data/raw/dr4/control_epoch_astrometry/manifest.json` still lists 5 batches, last written 08:09 ET. This check-in did not restart it.
- New since the last section, from the other session (commit d4fe809, 12:09 ET; `notes/vetting_toi1130_hats24.md`, `results/vetting/`):
  - HATS-24 (orbit, P = 1083 d, e = 0.950 at the bound, dlnl2 79.1): rejected there as a noise-model artefact; the period moves between 31 and 183 d across data cuts (`results/vetting/HATS-24_robustness.csv`).
  - TOI-1130 (orbit, P = 953 d, dlnl2 72.6): stable across cuts, reproduced with exogaia (`results/vetting/TOI-1130_exogaia/`), joint astrometry + RV fit in `results/vetting/TOI-1130_joint.csv`. The note keeps it a candidate, not a claim, until the real-data null exists.
- `results/dr4/manual_vetting.csv` still does not exist, so neither verdict is recorded where the dashboard reads it (`docs/RELEASE_DAY.md`, "Recording decisions"). The dashboard (`results/dr4/dashboard/index.html`) was last built 05:33 ET.
- This check-in changed no code, config or thresholds.

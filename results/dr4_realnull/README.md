# Release-day results at the real-data thresholds (adopted 8 Dec 2026)

Same DR4 epochs and fits as `results/dr4/`, which used the simulated-null thresholds. The only
difference is the classification thresholds, now taken from 875 real DR4 control stars.

## How this was made
- Thresholds: `results/thresholds_real.csv` (`scripts/calibrate_null_real.py`, 3 Dec 2026). At a
  false-alarm rate of 1e-4 per star:
  - orbit: dlnl2 > 81.0 (simulated null: 42.6)
  - 7-parameter acceleration: 51.5 (simulated: 21.7)
  - 9-parameter acceleration: 58.2 (simulated: 27.1)
- `config/release_day.json`: `thresholds_file` now points at `results/thresholds_real.csv`.
  The new key `sensitivity_file` points at `results/target_sensitivity_real.csv`, so the per-host
  m50/m90 limits in `results.csv`, the dashboard and `table/hosts.mrt` match the thresholds. The
  median m50 at P = 3 yr rises from 17.7 to 30.2 M_J.
- Table: `scripts/make_table.py results/dr4_realnull/results.csv --out results/dr4_realnull/table`.
- Fits: `scripts/release_day.py --source cache --out results/dr4_realnull` re-fitted all 760 hosts
  with epoch data, with 0 errors. Every dlnl2 matches `results/dr4/results.csv` exactly, so only the
  classifications changed.
- Remapped hosts: `scripts/fit_dr4_remapped.py --out results/dr4_remap/fit_realnull` fitted 35
  sources, with 0 errors. The result is 34 none and 1 acceleration; before, it was 5 orbits and
  3 accelerations.
- Completeness: `scripts/target_sensitivity.py --thresholds results/thresholds_real.csv --tag _real`
  refits the same injection-recovery runs (`results/injection_recovery.csv`) at the new orbit
  threshold. It writes `results/completeness_models_real.csv` and
  `results/target_sensitivity_real.csv`. The simulated-threshold files are unchanged; a rerun
  without options reproduces them.
- Population: `scripts/population_analysis.py results/dr4_realnull/results.csv --out
  results/dr4_realnull --completeness results/completeness_models_real.csv` writes
  `population_summary.json` and `host_completeness.csv` here.

## What changed (main 760 hosts)

| Class | Simulated thresholds | Real thresholds |
|---|---|---|
| orbit | 36 | 20 |
| acceleration | 40 | 14 |
| none | 684 | 726 |

- Of the old orbits, 19 stay orbits and 17 become none. Of the old accelerations, 14 stay,
  25 become none, and 1 becomes an orbit.
- 18 of the 20 orbits have dark-companion masses above 80 M_J, and most of them sit in the
  45–49 d and 88–97 d period clusters. These are binaries or systematics, not planets.
- The other two orbits:
  - **WASP-81**: P = 1238 d, 72 M_J, flagged brown_dwarf_mass. This is probably the RV brown
    dwarf WASP-81 c; compare the periods before citing.
  - **TOI-2537**: P = 1409 d, 7.3 M_J, flagged marginal (dlnl2 = 83.9, below 1.25 × 81). Not yet
    vetted; check it against the literature on this system's outer companion.
- **No detections remain in the population range** (1–13 M_J, P = 1–4 yr, not marginal). The two
  hosts that counted before now fall below the orbit threshold:
  - TOI-1130: dlnl2 = 72.6, a per-star false-alarm rate of about 2.5e-4.
  - TOI-2295: dlnl2 = 60.3.

## Population result (all hosts, P = 1–4 yr, 1–13 M_J)

| Geometry | Before (simulated thresholds) | Now (real thresholds) |
|---|---|---|
| Aligned | 2 detected, effective N 35.8, f < 0.17 (95%) | 0 detected, effective N 11.8, f < 0.24 (95%) |
| Isotropic | 2 detected, effective N 48.8 | 0 detected, effective N 17.0, f < 0.17 (95%) |

- The detection count fell, but completeness fell about threefold as well, so the upper limit is
  looser, not tighter.
- Caveat: the injections used simulated noise. Real noise has a heavier tail, so true completeness
  at this threshold may be lower still.
- These thresholds are conservative, because some of the "single" control stars probably host
  real companions.

The dashboard in `dashboard/` (12 MB) is rebuilt by the pipeline and is not committed.

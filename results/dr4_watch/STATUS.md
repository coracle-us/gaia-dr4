# Gaia DR4 watch: done

Last tick: 2026-12-03T10:43:39Z
Message: automatic part finished; vetting is next (docs/RELEASE_DAY.md)

- attention: ["27 hosts still have no epoch data after 5 launches", "post-run steps failed: ['calibrate_null_real'] (results/dr4_watch/post.log)"]
- probe: {"release": "Gaia DR4", "columns": ["solution_id", "source_id", "transit_id", "ra0", "dec0", "agis_source_excess_noise", "obs_time_tcb", "obs_time_bary_corr", "scan_pos_angle", "zeta", "parallax_factor_al", "parallax_factor_ac", "colour_factor_al", "colour_factor_ac", "nu_eff_used_in_astrometry", "nu_eff_error", "centroid_pos_al", "centroid_pos_ac", "calculated_pos_ac", "centroid_pos_error_al", "centroid_pos_error_ac", "used_by_agis_al", "used_by_agis_ac", "transit_acq_flags", "transit_proc_flags", "ccd_proc_flags", "multipeak", "blended", "ipd_error_al", "ipd_error_ac", "g_mag", "g_class", "gates", "source_dist_to_last_ci", "ac_rate", "sub_pixel_coord", "mu"], "classification": "orbit", "period_d": 579.0, "mass_mj": 10.987820045105371, "dlnl2_orbit": 252.4835318081864, "n_obs": 824, "model": "6p"}
- main_launches: 5
- main_pid: 20781
- post: {"calibrate_null_real": 1, "population_analysis": 0, "make_table": 0, "dashboard": 0}

Recent history:
- 2026-12-02T14:22:45Z [probing] Gaia-4 sanity OK: {'classification': 'orbit', 'period_d': 579.0, 'mass_mj': 10.987820045105371, 'dlnl2_orbit': np.float64(252.4835318081864), 'n_obs': 824, 'model': '6p'}
- 2026-12-02T14:22:45Z [main_running] main run launched (#1, pid 27830): /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/.venv/bin/python scripts/release_day.py --source datalink --out /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/results/dr4 --procs 16 --raw-dir /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/data/raw/dr4
- 2026-12-02T14:50:13Z [main_running] main run ended without a run_summary.json; relaunching (resumes)
- 2026-12-02T14:50:13Z [main_running] main run launched (#2, pid 30562): /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/.venv/bin/python scripts/release_day.py --source datalink --out /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/results/dr4 --procs 16 --raw-dir /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/data/raw/dr4
- 2026-12-03T03:23:30Z [main_running] main run ended without a run_summary.json; relaunching (resumes)
- 2026-12-03T03:23:30Z [main_running] main run launched (#3, pid 75106): /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/.venv/bin/python scripts/release_day.py --source datalink --out /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/results/dr4 --procs 16 --raw-dir /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/data/raw/dr4
- 2026-12-03T07:43:35Z [main_running] main run ended without a run_summary.json; relaunching (resumes)
- 2026-12-03T07:43:35Z [main_running] main run launched (#4, pid 9481): /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/.venv/bin/python scripts/release_day.py --source datalink --out /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/results/dr4 --procs 16 --raw-dir /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/data/raw/dr4
- 2026-12-03T10:23:38Z [main_running] main run ended without a run_summary.json; relaunching (resumes)
- 2026-12-03T10:23:38Z [main_running] main run launched (#5, pid 20781): /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/.venv/bin/python scripts/release_day.py --source datalink --out /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/results/dr4 --procs 16 --raw-dir /Users/mcbee/Documents/GitHub/coracle/gaia-dr4/data/raw/dr4
- 2026-12-03T10:33:38Z [main_running] ATTENTION: 27 hosts still have no epoch data after 5 launches
- 2026-12-03T10:33:38Z [main_running] main run done: 760 fitted, 27 missing, 0 errors, {'none': 684, 'acceleration': 40, 'orbit': 36}
- 2026-12-03T10:33:38Z [post_running] post-run chain launched (pid 21529)
- 2026-12-03T10:43:39Z [post_running] ATTENTION: post-run steps failed: ['calibrate_null_real'] (results/dr4_watch/post.log)
- 2026-12-03T10:43:39Z [done] automatic part finished; vetting is next (docs/RELEASE_DAY.md)

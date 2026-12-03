-- Black-hole scoping (notes/dr4_bh_scoping.md on claude/competent-pike-d91ffa). Save as 02_bh_dpac_table.csv
SELECT gaia_black_hole_candidate_id, gaia_black_hole_name, confidence_level, refute_reason,
       source_id, special_solution_flag, solution_type, period, period_error, eccentricity,
       significance, parallax, parallax_error, mass_function_astro, mass_function_spectro,
       m1, m2, m2_lower, m2_upper, m2_ref, phot_g_mean_mag, bp_rp, notes
FROM gaiadr4.bh_two_body_orbit

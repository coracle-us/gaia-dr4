-- Black-hole scoping (notes/dr4_bh_scoping.md on claude/competent-pike-d91ffa). Save as 04_bh_jerk_shortlist.csv
SELECT a.source_id, a.significance, a.flags, a.ruwe, a.tuwe, a.parallax, a.parallax_error,
       a.acceleration_ra, a.acceleration_ra_error, a.acceleration_dec, a.acceleration_dec_error,
       a.derivative_acceleration_ra, a.derivative_acceleration_ra_error,
       a.derivative_acceleration_dec, a.derivative_acceleration_dec_error,
       g.phot_g_mean_mag, g.bp_rp, g.radial_velocity, g.rv_nb_transits,
       r.rv_chisq_pvalue, r.rv_amplitude_robust, r.fraction_double_lined   -- verify r.* names
FROM gaiadr4.nss_acceleration_astro AS a
JOIN gaiadr4.gaia_source AS g ON g.source_id = a.source_id
LEFT OUTER JOIN gaiadr4.all_source_rvs AS r ON r.source_id = a.source_id
WHERE a.solution_type = 'Jerk' AND MOD(a.flags, 2) = 1
  AND a.parallax > 0.33 AND a.parallax/a.parallax_error > 5
  AND POWER(SQRT(POWER(a.acceleration_ra,2)+POWER(a.acceleration_dec,2))/a.parallax, 7)
      / (39.478 * POWER(SQRT(POWER(a.derivative_acceleration_ra,2)
                             +POWER(a.derivative_acceleration_dec,2))/a.parallax, 4)) > 0.5

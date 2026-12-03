-- Black-hole scoping (notes/dr4_bh_scoping.md on claude/competent-pike-d91ffa). Save as 05_bh_rv_trends.csv
SELECT s.source_id, s.solution_type, s.degree_of_trend, s.flags, s.f_statistics,
       s.mean_velocity, s.first_derivative_velocity, s.first_derivative_velocity_error,
       s.second_derivative_velocity, s.second_derivative_velocity_error,
       g.parallax, g.parallax_error, g.ruwe, g.phot_g_mean_mag, g.bp_rp
FROM gaiadr4.nss_non_linear_spectro AS s
JOIN gaiadr4.gaia_source AS g ON g.source_id = s.source_id
WHERE s.solution_type LIKE 'TrendSB1%'

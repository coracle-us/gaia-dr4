-- Black-hole scoping (notes/dr4_bh_scoping.md on claude/competent-pike-d91ffa). Save as 03_bh_jerk_histogram.csv
SELECT FLOOR(LOG10(f_proxy)*2)/2 AS log_f, COUNT(*) AS n
FROM (
  SELECT POWER(SQRT(POWER(acceleration_ra,2)+POWER(acceleration_dec,2))/parallax, 7)
         / (39.478 * POWER(SQRT(POWER(derivative_acceleration_ra,2)
                                +POWER(derivative_acceleration_dec,2))/parallax, 4)) AS f_proxy
  FROM gaiadr4.nss_acceleration_astro
  WHERE solution_type = 'Jerk'
    AND MOD(flags, 2) = 1                     -- bit 0: good solution
    AND parallax > 0.33 AND parallax/parallax_error > 5
    AND SQRT(POWER(derivative_acceleration_ra/derivative_acceleration_ra_error,2)
            +POWER(derivative_acceleration_dec/derivative_acceleration_dec_error,2)) > 5
) AS t
GROUP BY FLOOR(LOG10(f_proxy)*2)/2
ORDER BY log_f

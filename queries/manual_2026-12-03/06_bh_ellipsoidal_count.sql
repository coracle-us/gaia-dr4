-- Black-hole scoping (notes/dr4_bh_scoping.md on claude/competent-pike-d91ffa). Save as 06_bh_ellipsoidal_count.csv
SELECT COUNT(*) AS n_all,
       SUM(CASE WHEN r.grvs_mag <= 14 THEN 1 ELSE 0 END) AS n_epoch_rv   -- verify grvs_mag name
FROM gaiadr4.vari_compact_companion AS c
LEFT OUTER JOIN gaiadr4.all_source_rvs AS r ON r.source_id = c.source_id

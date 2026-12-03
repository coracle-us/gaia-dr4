-- WD-planet scoping (notes/dr4_gems_scoping.md on claude/vigilant-lovelace-0d51f3). Save as 08_wd_dr4_only_selection.csv
-- (b) Independent DR4-only selection, as a completeness check on (a): WD locus in the
--     colour–absolute-magnitude diagram, M_G > 5 + 5 (BP-RP), parallax > 33.3 mas.
SELECT g.source_id, g.ra, g.dec, g.parallax, g.parallax_over_error, g.phot_g_mean_mag,
       g.bp_rp, g.ruwe, g.astrometric_excess_noise
FROM gaiadr4.gaia_source AS g
WHERE g.parallax > 33.3 AND g.parallax_over_error > 10
  AND g.bp_rp IS NOT NULL
  AND g.phot_g_mean_mag + 5 * LOG10(g.parallax / 100.0) > 5 + 5 * g.bp_rp

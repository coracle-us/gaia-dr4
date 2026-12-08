# Vetting: TOI-1130 and HATS-24 (3 Dec 2026)

Both came out of the release-day run (`results/dr4/results.csv`) as "orbit" detections outside the
45–49 d / 88–97 d systematic clusters. Checks follow CLAUDE.md §5. Nothing here is a claim.

## HATS-24: rejected (not a companion)
- Release-day fit: P = 1083 d, e = 0.950 (at the search bound), 16.8 M_J, dlnl2 79.1. s_ccd fitted to 0.
- Robustness (`scripts/vet_host_orbit.py`, `results/vetting/HATS-24_robustness.csv`):
  - Every data cut finds a different period: 34 to 183 d, never ~1083 d.
    - Each fifth of the time span dropped in turn: 48, 58, 101, 34 and 38 d.
    - Odd vs even transits: 51 vs 183 d.
    - Top 1–3 most influential transits removed: 35–45 d.
    - Eccentricity capped at 0.7: 31 d.
  - dlnl2 stays at 33–76 throughout.
- **Verdict:** this is excess noise the per-CCD + per-transit noise model doesn't capture, not a Keplerian signal. Its period isn't stable, and e sits at the bound.
- Gaia epoch RVs: rms 6.3 km/s over 79 epochs, p = 4e-5 for constancy. For a G = 12.7 F star this probably reflects underestimated RV errors. It isn't evidence for the orbit. Note it for the noise study.
- Lesson: a high dlnl2 at an unstable period is a **noise-model failure mode**. The real-data null should count these.

## TOI-1130: robust astrometric signal; candidate outer giant (not yet a claim)
**System:** K7 dwarf, G = 10.9, 58.3 pc, M★ = 0.71 ± 0.02 M☉ (Korth+2023). Known planets: TOI-1130 b (4.1 d, Neptune) and c (8.35 d, hot Jupiter), transiting, i_c = 87.6°.

**Release-day fit:** P = 953 d, e = 0.38, a0 = 0.126 mas, dlnl2 = 72.6. The orbit threshold is 42.6 (FAP 1e-4 per star, simulated null); interim real controls give a 99th percentile of 36.

**Campbell posterior** (`scripts/vet_toi1130_rv.py`, `results/vetting/TOI-1130_rv_slope.csv`):
- P = 955 (+36 / −32) d
- e = 0.40 (+0.24 / −0.23)
- i = 100 ± 9°
- M_c = 3.26 (+0.44 / −0.41) M_J for M★ = 0.71
- minimum mutual inclination to planet c ≈ 8° (+10 / −6), i.e. consistent with coplanar
- predicted K = 89 (+25 / −14) m/s

**Robustness** (`results/vetting/TOI-1130_robustness.csv`): the period is re-found in every cut.

| Cut | Periods found | dlnl2 |
|---|---|---|
| Each fifth of the time span dropped in turn | 1193, 915, 967, 919, 975 d | 43–68 |
| Odd vs even transits (independent halves) | 985 vs 956 d | 27 vs 33, about half each, as expected |
| Top 1–3 most influential transits removed | 929–950 d | 60–63 |

- The 3 most influential transits carry 31% of the gain.
- The cascade's automatic flag says "not confirmed" only because one block gives 1193 d, which is 25% off (the flag's limit is 10%).

**Impostor checks:**
- DR3 RUWE 1.14; no DR4 NSS solution. The DPAC exoplanet table lists it only as a transit candidate (Gaia-TROI-00510), so DPAC has no astrometric orbit for it.
- A luminous stellar companion on a 2.6-yr orbit would induce K ≳ km/s. The published RVs show only a slow trend, which excludes a stellar companion: this is the twin/binary photocentre check.
- Literature RVs: Korth et al. 2023 (A&A 675, A115) report a linear RV trend "likely due to the existence of an outer companion" in 49 HARPS + 20 PFS RVs from 2019 Sep–Nov (70-day baseline).
  - Slope 0.495 ± 0.021 m/s/d. **Verified** against their Table 3 in the arXiv LaTeX source, now saved as `data/raw/literature_rv/korth2023_toi1130/aanda.tex`.
  - A 2024 CHEOPS photodynamical study (A&A, aa50974-24) also reports a linear trend. Its RVs are not used here yet.
- **First pass (superseded):** the astrometry-only posterior predicted |slope| = 0.23 (+0.14 / −0.11) m/s/d, and only 4.5% of it lay within 2σ of the observed slope (`scripts/vet_toi1130_rv.py`). That was a prior-volume effect: the astrometry alone leaves e and the periastron phase loose. The joint fit below is the proper test.
- **Joint astrometry + RV fit** (`scripts/vet_toi1130_joint.py`; outputs `results/vetting/TOI-1130_joint.csv`, `TOI-1130_joint_post.csv` and `TOI-1130_joint_run.log`):
  - Model: the 69 RVs, the outer orbit shared with the DR4 astrometry, and planets b and c given free sin + cos terms at P and P/2.
  - Fitted with free RV jitter, the RVs alone give slope 0.486 ± 0.022 m/s/d, a trend significant at Δ(2lnL) = 123.
  - Joint ML: P = 975 d, e = 0.17, K = 91 m/s, 3.52 M_J. The orbit's slope over the RV epochs is 0.489 m/s/d.
  - It costs the astrometry Δ(2lnL) = 5.2 against its own best fit. The tension statistic 2[lnL_astro + lnL_RV,linear − lnL_joint] is **0.7**: no tension.
  - With activity terms added at P_rot = 25.6 d: joint ML P = 949 d, e at 0, tension 4.0 (≈ 2σ for 1 dof). Same conclusion, slightly less comfortable.
  - **Joint posterior** (baseline; emcee with isotropic, log-uniform-a0 priors; 6000 samples; medians with 68% intervals, 95% in brackets):

    | Parameter | Value |
    |---|---|
    | P | 959 (+38 / −39) d |
    | e | 0.08 (+0.07 / −0.06), 95% < 0.23 |
    | i | 98 ± 8° |
    | Ω | 171 ± 10° |
    | K | 84 (+9 / −8) m/s |
    | M_c | **3.32 ± 0.28 M_J** (M★ = 0.712) |
    | Minimum mutual inclination to c | 5.8° (+8.1 / −4.3) [0.2–25°] |
    | Predicted slope | 0.486 ± 0.024 m/s/d; 88% of the posterior lies within 2σ of the published value |

  - ω is barely constrained, because 70 days of RVs only see the slope.

**Independent re-fit (exogaia 0.1.3, T. Stolker; separate agent, blind to our numbers).** Scripts and logs are in `results/vetting/TOI-1130_exogaia/`.
- It used the same DR4 epochs (500 AGIS-used CCD rows in 57 transits), a 5-parameter single-star model and one per-CCD jitter term.
- Least squares: P = 954 ± 30 d, e = 0.40 ± 0.16, a0 = 0.126 ± 0.012 mas, i = 100.5 ± 7.6°, Ω = 168 ± 8°.
- dynesty (period prior 10–5000 d): P = 950 (+29 / −27) d, M_c = 3.23 ± 0.33 M_J.
  - The whole posterior lies at 600–1500 d (95%: 896–1005 d).
- With jitter, Δ(−2lnL) is 131 against the single star (ΔBIC ≈ 87). Without jitter, Δχ² is 247.
- Period profile from 50 to 4000 d: one dominant peak at 965 d. All other peaks sit at e = 0.9 with lower Δχ², and restarts from them stay at least 55.7 worse in −2lnL.
- **This agrees with our pipeline (P 955 d, e 0.40, a0 0.126 mas, i 100°, 3.26 M_J) to well within the errors.** Two codes and two noise models give the same orbit.

**Still to do before any claim:**
1. ~~Independent re-fit with exogaia~~ done: it agrees.
2. ~~Joint astrometry + RV fit with the Korth+2023 RVs~~ done: consistent, tension 0.7 (4.0 with activity terms).
   - Still open: add the 2024 CHEOPS-paper RVs (if new) and any later RVs.
   - Prediction: K ≈ 84 m/s with P ≈ 2.6 yr, so a few RVs spread over one season would confirm or kill this outright.
3. ~~The real-data null~~ done 3 Dec 13:27 ET: `scripts/calibrate_null_real.py` on 875 DR4 control stars (RUWE < 1.1, no NSS, near the hosts in G and sky), giving `results/calibration_null_real.csv` and `results/thresholds_real.csv`.
   - Orbit thresholds: 39.1 / 60.1 / 81.0 at FAP 1e-2 / 1e-3 / 1e-4 per star (exponential-tail fit). The simulated null gave 28.8 / 35.1 / 42.6, so real data have a heavier tail.
   - TOI-1130's dlnl2 = 72.6 corresponds to a per-star FAP of about 2.5e-4. Over 787 hosts, that means about an 18% chance that at least one host reaches it by noise alone. **The astrometry alone is not decisive.** The independent RV trend is what carries the case.
   - The 163 controls with G = 10.4–11.4 (TOI-1130 is at 10.9) have a maximum of 39.8, and none come near 72.6.
   - These thresholds are conservative: some "single" controls host real companions.
   - **Adopted 8 Dec 2026** (`results/dr4_realnull/README.md`). At the new orbit threshold of 81.0, TOI-1130 is classified "none" and no longer counts as a population detection. It stays a vetting candidate because of the RV trend, and new RVs (K ≈ 84 m/s predicted) would settle it. One control (Gaia DR4 2126818743574969472, G = 14.4) reaches 101.
4. Check the DR4 epoch RVs (G_RVS ≈ 10; K ≈ 90 m/s is below Gaia's RV precision, so they can only exclude a stellar companion).
5. Literature: confirm no 2025–2026 detection of TOI-1130 d. A quick search found none.

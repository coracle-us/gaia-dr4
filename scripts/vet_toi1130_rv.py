"""TOI-1130: is the DR4 astrometric orbit consistent with the published RV trend?

Korth et al. 2023 (A&A 675, A115; arXiv:2305.15565, Sect. 3.5 / Table 3) fit a linear RV trend of
0.495 +- 0.021 m/s/day to HARPS + PFS RVs taken 2019 Sep 12 - Nov 19 (BJD_TDB 2458738.5 - 2458806.5),
"possibly due to the presence of an outer massive companion". (Numbers from the arXiv HTML; check
against the published Table 3 before citing.)

Astrometry fixes the star's orbit up to the (omega, Omega) -> (omega + pi, Omega + pi) ambiguity, which
flips the sign of the RV curve; so the test is on |dv/dt|. For each posterior draw (Campbell elements,
companions.posterior.sample_orbit_campbell) predict the star's RV over that window and its mean slope.
Writes results/vetting/TOI-1130_rv_slope.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from companions.archive import ZipCacheSource  # noqa: E402
from companions.epoch import EpochData  # noqa: E402
from companions.posterior import companion_mass_mj, sample_orbit_campbell  # noqa: E402
from companions.search import search_orbit_ml  # noqa: E402

SID = 6715688452614516736
J2017_5 = 2451545.0 + 17.5 * 365.25
WINDOW_BJD = (2458738.5, 2458806.5)
SLOPE_OBS, SLOPE_ERR = 0.495, 0.021          # m/s/day
AU_PER_YR = 4740.47                          # m/s
MSTAR = (0.71, 0.745)                        # Korth+2023 Table 2; our targets.csv value


def kepler_E(M, e):
    E = M.copy()
    for _ in range(50):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def rv(t_yr, P, e, tp, omega, K):
    M = 2 * np.pi * (t_yr - tp) / P
    E = kepler_E(np.mod(M, 2 * np.pi), e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return K * (np.cos(nu + omega) + e * np.cos(omega))


def main():
    tab = ZipCacheSource(ROOT / "data/raw/dr4/epoch_astrometry").fetch([SID])[SID]
    ep = EpochData.from_table(tab, SID)
    ml = search_orbit_ml(ep, model="6p")
    post = sample_orbit_campbell(ep, ml, model="6p", n_walkers=40, n_steps=3000, burn=1200)
    plx = post.linear[:, 2]
    a_star = post.a0 / plx                                       # AU (photocentre = star, dark companion)
    K = 2 * np.pi * a_star * np.sin(post.inc) / (post.period * np.sqrt(1 - post.e ** 2)) * AU_PER_YR
    t0, t1 = ((np.array(WINDOW_BJD) - J2017_5) / 365.25)
    slope = (rv(np.full_like(K, t1), post.period, post.e, post.tp, post.omega, K)
             - rv(np.full_like(K, t0), post.period, post.e, post.tp, post.omega, K)) / (WINDOW_BJD[1] - WINDOW_BJD[0])
    out = pd.DataFrame(dict(period_d=post.period * 365.25, e=post.e, inc_deg=np.rad2deg(post.inc), K_ms=K,
                            abs_slope_ms_per_day=np.abs(slope),
                            **{f"mass_mj_M{m}": companion_mass_mj(post.a0, plx, post.period, m) for m in MSTAR}))
    (ROOT / "results/vetting").mkdir(parents=True, exist_ok=True)
    out.to_csv(ROOT / "results/vetting/TOI-1130_rv_slope.csv", index=False, float_format="%.5g")
    q = lambda x: np.percentile(x, [5, 16, 50, 84, 95]).round(3).tolist()
    print("ML: P %.1f d, e %.2f, dlnl2 %.1f" % (ml.period * 365.25, ml.e, ml.dlnl2))
    for c in out.columns:
        print(f"{c:22s} 5/16/50/84/95%: {q(out[c])}")
    s = out.abs_slope_ms_per_day
    print(f"observed |slope| {SLOPE_OBS} +- {SLOPE_ERR} m/s/day; "
          f"posterior fraction within 2 sigma of it: {((s - SLOPE_OBS).abs() < 2 * SLOPE_ERR).mean():.3f}; "
          f"fraction with |slope| >= observed: {(s >= SLOPE_OBS).mean():.3f}")


if __name__ == "__main__":
    main()

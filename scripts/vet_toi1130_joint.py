"""TOI-1130: joint fit of the DR4 epoch astrometry and the published HARPS + PFS RVs (Korth+2023).

Does the ~950 d astrometric orbit agree with the RV trend Korth+2023 saw over 70 days in 2019?

Inputs : DR4 epochs from the local DataLink cache (data/raw/dr4/epoch_astrometry)
         data/raw/literature_rv/korth2023_toi1130/aanda.tex (arXiv source; tables
         tab:toi-1130_harps, tab:toi-1130_pfs; 49 + 20 RVs, BJD_TDB - 2457000)
Outputs: results/vetting/TOI-1130_joint.csv        (ML fits and the tension statistic, per variant)
         results/vetting/TOI-1130_joint_post.csv   (joint posterior samples, baseline variant)

RV model: one offset and one jitter per instrument; the two transiting planets b (4.07 d) and c
(8.35 d) each get sin + cos terms at P and P/2 (free phase and amplitude, eccentricity to first
order: Korth e_b = 0.054, e_c = 0.046; TTV phase drift over 70 d absorbed by the free phase).
Variant "activity" adds sin + cos at P_rot = 25.6 d and P_rot / 2 (Korth Table 3).
Fits per variant:
  astro   astrometry-only ML orbit (search_orbit_ml, 6p)
  rv_lin  RVs only, outer companion as a free linear trend (Korth's model)
  joint   astrometry + RVs with the outer orbit shared (companions.joint.fit_joint_ml)
  tension = 2 [lnL(astro) + lnL(rv_lin) - lnL(joint)]: the RVs' preference for a free slope over
            the slope the astrometric orbit implies (~chi^2 with ~1 dof).
Posterior (baseline): emcee over the joint parameters with the Campbell priors of
companions.posterior.campbell_log_prob, plus flat RV jitters >= 0.

    .venv/bin/python scripts/vet_toi1130_joint.py [--no-post]
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from companions.archive import ZipCacheSource  # noqa: E402
from companions.epoch import DAYS_PER_YEAR, JD_REF_EPOCH, EpochData  # noqa: E402
from companions.joint import RVData, _evaluate, fit_joint_ml, rv_kepler  # noqa: E402
from companions.noise import gls  # noqa: E402
from companions.posterior import companion_mass_mj  # noqa: E402
from companions.search import search_orbit_ml  # noqa: E402

SID = 6715688452614516736
TEX = ROOT / "data/raw/literature_rv/korth2023_toi1130/aanda.tex"
OUT = ROOT / "results/vetting"
MSTAR = 0.712                                   # Korth+2023 Table 3 (photodynamical posterior)
INNER_P_D = (4.07445, 8.350231)                 # b, c (Korth Table 3)
P_ROT_D = 25.6
I_C_DEG = 92.44                                 # planet c; i and 180 - i are degenerate
SLOPE_PUB = (0.495, 0.021)                      # m/s/day, Korth Table 3


def read_korth_rvs(tex: Path) -> pd.DataFrame:
    text = tex.read_text()
    rows = []
    for label, inst in (("tab:toi-1130_harps", "HARPS"), ("tab:toi-1130_pfs", "PFS")):
        block = text[text.index("\\label{" + label):]
        block = block[block.index("\\midrule"):block.index("\\bottomrule")]
        for line in block.splitlines():
            parts = [p.strip() for p in line.replace("\\\\", "").split("&")]
            if len(parts) >= 3 and re.fullmatch(r"\d{4}\.\d+", parts[0]):
                rows.append((float(parts[0]) + 2457000.0, float(parts[1]), float(parts[2]), inst))
    return pd.DataFrame(rows, columns=["bjd_tdb", "rv", "err", "inst"])


@dataclass
class HarmonicRV(RVData):
    """RVData whose inner planets get free sin + cos at P and P/2; optional activity harmonics."""
    extra_periods_yr: tuple = ()

    def linear_design(self) -> np.ndarray:
        cols = [(self.inst == k).astype(float) for k in range(self.n_inst)]
        for p in [p for p, _ in self.inner] + list(self.extra_periods_yr):
            for h in (1, 2):
                ph = 2 * np.pi * h * self.t / p
                cols += [np.sin(ph), np.cos(ph)]
        return np.column_stack(cols)


def make_rv(df: pd.DataFrame, activity: bool) -> HarmonicRV:
    base = RVData.from_bjd_tdb(df.bjd_tdb, df.rv, df.err, list(df.inst),
                               inner_bjd=[(p, 2458657.9) for p in INNER_P_D])
    extra = (P_ROT_D / DAYS_PER_YEAR,) if activity else ()
    return HarmonicRV(base.t, base.rv, base.err, base.inst, base.inst_names, base.inner, extra)


def fit_rv_trend(rv: HarmonicRV, slope: bool = True):
    """ML over the instrument jitters; linear terms (offsets, harmonics, slope) profiled.
    Returns (lnL, slope [m/s/day], jitters)."""
    base = rv.linear_design()
    design = np.column_stack([base, rv.t * DAYS_PER_YEAR]) if slope else base

    def nll(lnj):
        f = gls(design, rv.rv, rv.err**2 + np.exp(lnj)[rv.inst] ** 2, np.arange(len(rv.rv)), 0.0)
        return -f.lnlike
    best = min((minimize(nll, np.full(rv.n_inst, np.log(j0)), method="Nelder-Mead",
                         options={"xatol": 1e-6, "fatol": 1e-9, "maxiter": 4000})
                for j0 in (0.3, 2.0, 8.0)), key=lambda s: s.fun)
    jit = np.exp(best.x)
    f = gls(design, rv.rv, rv.err**2 + jit[rv.inst] ** 2, np.arange(len(rv.rv)), 0.0)
    return -best.fun, (f.params[-1] if slope else np.nan), (np.sqrt(f.cov[-1, -1]) if slope else np.nan), jit


def slope_in_window(rv: HarmonicRV, period, e, tp, k, om) -> float:
    """Best-fit straight-line slope (m/s/day) of the outer orbit's RV curve sampled at the RV epochs."""
    v = rv_kepler(rv.t, period, e, tp, k, om)
    return float(np.polyfit(rv.t * DAYS_PER_YEAR, v, 1)[0])


def min_mutual_inc(inc_rad) -> np.ndarray:
    i = np.rad2deg(np.asarray(inc_rad))
    return np.minimum(np.abs(i - I_C_DEG), np.abs(i - (180 - I_C_DEG)))


def joint_log_prob(x, ep, rv, model, p_lo, p_hi, e_max, ln_a_lo, ln_a_hi):
    period, e, m0, ln_a, cos_i, om, big_om, s_ccd, s_tr = x[:9]
    if not (p_lo < period < p_hi and 0 <= e < e_max and ln_a_lo < ln_a < ln_a_hi
            and -1 <= cos_i <= 1 and s_ccd >= 0 and s_tr >= 0 and np.all(x[9:] >= 0)
            and np.all(x[9:] < 100) and np.all(np.isfinite(x))):
        return -np.inf
    theta = np.concatenate([[period, e, m0, np.exp(ln_a), cos_i, om, big_om, s_ccd, s_tr], x[9:]])
    try:
        astro, rvfit, *_ = _evaluate(theta, ep, rv, model)
        lp = (astro.lnlike + 0.5 * np.linalg.slogdet(astro.cov)[1]
              + rvfit.lnlike + 0.5 * np.linalg.slogdet(rvfit.cov)[1])
    except np.linalg.LinAlgError:
        return -np.inf
    return float(lp) if np.isfinite(lp) else -np.inf


def sample_joint(ep, rv, res, n_walkers=48, n_steps=4000, burn=1500, seed=1):
    import emcee
    x0 = res.theta.copy()
    x0[3] = np.log(res.theta[3])
    x0[1] = min(x0[1], 0.9)
    scale = np.array([1e-3 * x0[0], 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 1e-3, 1e-3]
                     + [0.05] * rv.n_inst)
    rng = np.random.default_rng(seed)
    p0 = x0 + scale * rng.standard_normal((n_walkers, len(x0)))
    p0[:, 1] = np.clip(np.abs(p0[:, 1]), 0, 0.949)
    p0[:, 4] = np.clip(p0[:, 4], -1, 1)
    p0[:, 7:] = np.abs(p0[:, 7:])
    args = (ep, rv, "6p", 0.7 * x0[0], 1.3 * x0[0], 0.95, x0[3] - 5, x0[3] + 3)
    sampler = emcee.EnsembleSampler(n_walkers, len(x0), joint_log_prob, args=args)
    sampler.random_state = np.random.RandomState(seed).get_state()
    sampler.run_mcmc(p0, n_steps, progress=False)
    chain = sampler.get_chain(discard=burn, flat=True)
    rows = []
    for x in chain[:: max(1, len(chain) // 6000)]:
        theta = np.concatenate([x[:3], [np.exp(x[3])], x[4:]])
        astro, _, k, tp, inc = _evaluate(theta, ep, rv, "6p")
        plx = astro.params[2]
        rows.append(dict(period_d=x[0] * DAYS_PER_YEAR, e=x[1], a0_mas=np.exp(x[3]),
                         inc_deg=np.rad2deg(inc), omega_deg=np.rad2deg(x[5]) % 360,
                         Omega_deg=np.rad2deg(x[6]) % 360, K_ms=k,
                         mass_mj=float(companion_mass_mj(np.exp(x[3]), plx, x[0], MSTAR)),
                         slope_ms_day=slope_in_window(rv, x[0], x[1], tp, k, x[5]),
                         min_dI_deg=float(min_mutual_inc(inc)),
                         **{f"jit_{n}": x[9 + j] for j, n in enumerate(rv.inst_names)}))
    return pd.DataFrame(rows), float(np.mean(sampler.acceptance_fraction))


def main():
    df = read_korth_rvs(TEX)
    assert (df.inst == "HARPS").sum() == 49 and (df.inst == "PFS").sum() == 20, df.inst.value_counts()
    tab = ZipCacheSource(ROOT / "data/raw/dr4/epoch_astrometry").fetch([SID])[SID]
    ep = EpochData.from_table(tab, SID)
    astro = search_orbit_ml(ep, model="6p")
    print(f"{len(df)} RVs; BJD {df.bjd_tdb.min():.1f}-{df.bjd_tdb.max():.1f}; astrometry-only ML: "
          f"P {astro.period * DAYS_PER_YEAR:.1f} d, e {astro.e:.2f}, lnL {astro.fit.lnlike:.2f}", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    rows, base = [], None
    for variant in ("baseline", "activity"):
        rv = make_rv(df, activity=variant == "activity")
        lnl_lin, slope, slope_err, jit_lin = fit_rv_trend(rv, slope=True)
        lnl_flat, *_ = fit_rv_trend(rv, slope=False)
        res = fit_joint_ml(ep, rv, model="6p", start=astro, n_restarts=3)
        plx = res.astro_fit.params[2]
        pred = slope_in_window(rv, res.period, res.e, res.tp, res.k, res.omega)
        row = dict(variant=variant, n_rv=len(df), rv_slope_free=slope, rv_slope_free_err=slope_err,
                   lnl_rv_slope=lnl_lin, lnl_rv_noslope=lnl_flat,
                   trend_significance_dlnl2=2 * (lnl_lin - lnl_flat),
                   joint_period_d=res.period * DAYS_PER_YEAR, joint_e=res.e,
                   joint_a0_mas=res.a0, joint_inc_deg=np.rad2deg(res.inc),
                   joint_omega_deg=np.rad2deg(res.omega), joint_Omega_deg=np.rad2deg(res.big_omega),
                   joint_K_ms=res.k,
                   joint_mass_mj=float(companion_mass_mj(res.a0, plx, res.period, MSTAR)),
                   joint_slope_in_window=pred,
                   joint_rv_jitters=";".join(f"{n}={j:.2f}" for n, j in zip(rv.inst_names, res.rv_jitter)),
                   rv_slope_model_jitters=";".join(f"{n}={j:.2f}" for n, j in zip(rv.inst_names, jit_lin)),
                   lnl_astro_only=astro.fit.lnlike, lnl_joint_astro=res.lnlike_astro,
                   lnl_joint_rv=res.lnlike_rv, lnl_joint=res.lnlike,
                   tension=2 * (astro.fit.lnlike + lnl_lin - res.lnlike),
                   astro_cost=2 * (astro.fit.lnlike - res.lnlike_astro),
                   rv_cost=2 * (lnl_lin - res.lnlike_rv))
        rows.append(row)
        print(pd.Series(row).to_string(), "\n", flush=True)
        if variant == "baseline":
            base = (rv, res)
    pd.DataFrame(rows).to_csv(OUT / "TOI-1130_joint.csv", index=False, float_format="%.5g")

    if "--no-post" in sys.argv:
        return
    rv, res = base
    post, acc = sample_joint(ep, rv, res)
    post.to_csv(OUT / "TOI-1130_joint_post.csv", index=False, float_format="%.5g")
    q = lambda c: np.percentile(post[c], [2.5, 16, 50, 84, 97.5]).round(3).tolist()
    print(f"joint posterior (baseline; acceptance {acc:.2f}; {len(post)} samples), 2.5/16/50/84/97.5%:")
    for c in post.columns:
        print(f"  {c:14s} {q(c)}")
    s = post.slope_ms_day
    print(f"published slope {SLOPE_PUB[0]} +- {SLOPE_PUB[1]}; posterior slope within 2 sigma: "
          f"{((s - SLOPE_PUB[0]).abs() < 2 * SLOPE_PUB[1]).mean():.3f}")


if __name__ == "__main__":
    main()

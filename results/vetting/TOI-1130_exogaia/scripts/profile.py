"""Period profile with exogaia's own Kepler solver + linear TI least squares (finer grid than orbit_grid),
then exogaia orbit_fit(inc_jitter=True) started from the best grid point in several period windows."""
import sys; sys.path.insert(0, sys.argv[1])
from common import *
import pickle, io, contextlib
from exogaia.models import KeplerModel
from exogaia.utils import calc_sma_from_ti, thiele_innes_to_campbell
ga = load(verbose=False)
ls = LeastSquares(ga)
ls.singl_5param(verbose=False); chi2_single = ls.chi2
dt = ls.data_table
obs_pos = dt["centroid_pos_al"].to_numpy(float); ry = dt["relative_time_year"].to_numpy(float)
s = dt["sin_scan_ang"].to_numpy(float); c = dt["cos_scan_ang"].to_numpy(float); pf = dt["parallax_factor_al"].to_numpy(float)
km = KeplerModel(epoch_astrometry=ga, verbose=False)
logp = np.linspace(np.log10(50), np.log10(4000), 300)
eccs = np.linspace(0.0, 0.9, 19); taus = np.linspace(0, 1, 24, endpoint=False)
prof = np.full(logp.size, np.inf); arg = [None]*logp.size
for i, lp in enumerate(logp):
    P = 10**lp
    for e in eccs:
        for tau in taus:
            x, y = km.solve_kepler(P, e, tau)
            D = np.column_stack([s, c, pf, ry*s, ry*c, x*c, x*s, y*c, y*s])
            _, bp, cov, _ = ls.least_squares(D, obs_pos=obs_pos, verbose=False)
            if ls.chi2 < prof[i]:
                prof[i] = ls.chi2; arg[i] = (np.hstack([bp, P, e, tau]), cov)
np.savetxt(X/"work"/"period_profile.txt", np.column_stack([10**logp, chi2_single - prof]), header="P_day dchi2(single-orbit, no jitter, per-CCD errors)")
P = 10**logp; d = chi2_single - prof
print("chi2_single", chi2_single)
# local maxima
loc = [i for i in range(1, len(d)-1) if d[i] >= d[i-1] and d[i] >= d[i+1]]
loc = sorted(loc, key=lambda i: -d[i])[:12]
print("top local maxima of dchi2 vs P:")
for i in loc: print(f"  P={P[i]:8.1f}  dchi2={d[i]:7.1f}  e={arg[i][0][10]:.2f}")
for lo, hi in [(50,100),(100,300),(300,600),(600,1500),(1500,4000)]:
    m = (P>=lo)&(P<hi); i = np.where(m)[0][np.argmax(d[m])]
    print(f"window {lo}-{hi}: best P={P[i]:.1f} dchi2={d[i]:.1f}")
# multistart orbit_fit from each listed local max
res = []
for i in loc:
    gp, cov = arg[i]
    sma0, _ = calc_sma_from_ti(gp, cov)
    with contextlib.redirect_stdout(io.StringIO()):
        bp = thiele_innes_to_campbell(SID, sma0, gp, verbose=False)
    l2 = LeastSquares(ga); l2.best_param = np.asarray(bp, float)
    with contextlib.redirect_stdout(io.StringIO()):
        l2.orbit_fit(inc_jitter=True, verbose=False)
    obs_err = dt["centroid_pos_error_al"].to_numpy(float)
    # -2 lnL (Gaussian, with jitter), same model as orbit_fit
    from exogaia.utils import param_list_to_dict
    r = KeplerModel(epoch_astrometry=ga, verbose=False).calc_residuals(param_list_to_dict(l2.best_param))
    var = obs_err**2 + l2.jitter**2
    m2lnl = np.sum(r**2/var + np.log(2*np.pi*var))
    res.append((P[i], l2.best_param[5], l2.best_param[6], l2.best_param[8], l2.jitter, m2lnl, l2.fit_success))
    print(f"start P={P[i]:7.1f} -> P={l2.best_param[5]:8.2f} e={l2.best_param[6]:.3f} a0={l2.best_param[8]:.4f} jit={l2.jitter:.4f} -2lnL={m2lnl:.2f} ok={l2.fit_success}")
pickle.dump(res, open(X/"work"/"multistart.pkl","wb"))

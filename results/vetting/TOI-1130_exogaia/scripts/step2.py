import sys; sys.path.insert(0, sys.argv[1])
from common import *
import pickle
npts = int(sys.argv[2]); jit = sys.argv[3] == "1"
ga = load(verbose=False)
ls = LeastSquares(ga)
ls.singl_5param(verbose=False); chi2_single = ls.chi2
t0 = time.time()
ls.orbit_grid(n_points=npts, plot_file=None, verbose=False)
print("grid time", time.time()-t0, "grid best chi2", ls.chi2, "param", ls.best_param)
ls.orbit_fit(inc_jitter=jit, verbose=True)
print("RESULT npts", npts, "jitter", jit, "chi2_single", chi2_single, "chi2_orbit", ls.chi2, "ndof", ls.n_dof, "jitter", ls.jitter, ls.jitter_sigma)
pickle.dump(dict(best_param=ls.best_param, cov=ls.param_cov, chi2=ls.chi2, jitter=ls.jitter, jsig=ls.jitter_sigma, chi2_single=chi2_single), open(X/"work"/f"orbitfit_n{npts}_j{int(jit)}.pkl","wb"))

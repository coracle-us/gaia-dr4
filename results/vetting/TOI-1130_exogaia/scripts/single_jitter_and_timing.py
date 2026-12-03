import sys; sys.path.insert(0, sys.argv[1])
from common import *
import pickle, io, contextlib
from scipy.optimize import minimize_scalar
from exogaia.samplers import NestedSampler
ga = load(verbose=False)
dt = ga.data_table
y = dt["centroid_pos_al"].to_numpy(float); err = dt["centroid_pos_error_al"].to_numpy(float)
ry = dt["relative_time_year"].to_numpy(float); s = dt["sin_scan_ang"].to_numpy(float); c = dt["cos_scan_ang"].to_numpy(float); pf = dt["parallax_factor_al"].to_numpy(float)
D = np.column_stack([s, c, pf, ry*s, ry*c])
def m2lnl(j):
    var = err**2 + j**2; w = 1/var
    th = np.linalg.solve(D.T @ (D*w[:,None]), D.T @ (w*y))
    r = y - D @ th
    return np.sum(r**2*w + np.log(2*np.pi*var))
r = minimize_scalar(m2lnl, bounds=(0, 1), method="bounded")
print(f"single-star 5p + jitter: jitter={r.x:.4f} mas  -2lnL={r.fun:.2f}")
print(f"single-star 5p no jitter: -2lnL={m2lnl(0.0):.2f}")
with contextlib.redirect_stdout(io.StringIO()):
    ns = NestedSampler(ga)
p = np.array([0.006,0.039,17.08,12.69,-27.42,954.,0.40,0.45,0.126,np.radians(100.5),np.radians(139.5),np.radians(168.)])
t0=time.time()
for _ in range(200): ns.log_likelihood(p)
print("lnL eval ms:", (time.time()-t0)/200*1e3, "lnL", ns.log_likelihood(p))

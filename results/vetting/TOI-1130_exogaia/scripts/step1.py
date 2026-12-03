import sys; sys.path.insert(0, sys.argv[1])
from common import *
import pickle
ga = load()
dt = ga.data_table
print("N CCD obs:", len(dt), " N transits:", dt["transit_id"].nunique())
print("time span (yr):", dt["obs_time_tcb"].min(), dt["obs_time_tcb"].max())
print("ra0/dec0 unique:", dt["ra0"].nunique(), dt["dec0"].nunique())
print("median err (mas):", np.median(dt["centroid_pos_error_al"].astype(float)))
ga_attrs = dict(ra_ref=ga.ra_ref, dec_ref=ga.dec_ref, parallax=ga.parallax, pm_ra=ga.pm_ra, pm_dec=ga.pm_dec, g_mag=ga.g_mag, u0=ga.u0_norm)
print(ga_attrs)
dt.to_pickle(X / "work" / "data_table.pkl")
pickle.dump(ga_attrs, open(X/"work"/"query_attrs.pkl","wb"))
ls = LeastSquares(ga)
ls.singl_5param(verbose=True)
print("SINGLE chi2 =", ls.chi2, "ndof", ls.n_dof)

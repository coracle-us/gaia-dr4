"""exogaia NestedSampler (dynesty), default exogaia priors, restrict_node=True.
exogaia's samplers have no jitter term, so per-CCD errors are inflated in quadrature (in memory only)
by the ML jitter from orbit_fit(inc_jitter=True): 0.0748 mas."""
import sys; sys.path.insert(0, sys.argv[1])
from common import *
from exogaia.samplers import NestedSampler
if __name__ == "__main__":
    jit = float(sys.argv[2]); tag = sys.argv[3]
    ga = load(verbose=False)
    e = ga.data_table["centroid_pos_error_al"].to_numpy(float)
    ga.data_table["centroid_pos_error_al"] = np.sqrt(e**2 + jit**2)
    ns = NestedSampler(ga, least_squares=None, restrict_node=True)
    t0 = time.time()
    ns.run_dynesty(pickle_file=str(X/"work"/f"dynesty_{tag}.pkl"), n_live_points=500,
                   output_folder=str(X/"work"/f"dynesty_{tag}")+"/", n_pool=8)
    print("dynesty wall time (s):", time.time() - t0)

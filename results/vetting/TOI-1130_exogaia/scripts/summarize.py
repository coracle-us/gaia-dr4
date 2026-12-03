import sys; sys.path.insert(0, sys.argv[1])
from common import *
import pickle
from exogaia.utils import calc_mass_from_sma
d = pickle.load(open(sys.argv[2], "rb"))
s = d["samples"]; print("n samples", s.shape, "lnZ", d["ln_z"])
rng = np.random.default_rng(1)
names = ["ra_off","dec_off","plx","pmra","pmdec","P","e","tau","a0","i","omega","Omega"]
for k, n in enumerate(names):
    v = s[:, k].copy()
    if k >= 9: v = np.degrees(v)
    q = np.percentile(v, [2.5, 16, 50, 84, 97.5])
    print(f"{n:8s} median {q[2]:.4f}  -{q[2]-q[1]:.4f} +{q[3]-q[2]:.4f}   95%: [{q[0]:.4f}, {q[4]:.4f}]")
m1 = rng.normal(0.71, 0.02, len(s))
m2 = np.array([calc_mass_from_sma(float(a), float(p), float(pl), float(m))[1] for a, p, pl, m in zip(s[:,8], s[:,5], s[:,2], m1)])
mj = m2 / 9.547919e-4
q = np.percentile(mj, [2.5, 16, 50, 84, 97.5]); print(f"M_c [MJ] median {q[2]:.3f} -{q[2]-q[1]:.3f} +{q[3]-q[2]:.3f}  95%: [{q[0]:.3f},{q[4]:.3f}]")
q = np.percentile(m2, [16,50,84]); print(f"M_c [Msun] {q[1]:.3e} -{q[1]-q[0]:.3e} +{q[2]-q[1]:.3e}")
P = s[:,5]
for lo, hi in [(10,100),(100,600),(600,1500),(1500,5000)]:
    print(f"posterior frac P in [{lo},{hi}): {np.mean((P>=lo)&(P<hi)):.4f}")
print("max lnL sample:", s[np.argmax(d["ln_like"])][:9], np.degrees(s[np.argmax(d["ln_like"])][9:]), d["ln_like"].max())

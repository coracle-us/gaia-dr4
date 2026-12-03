import numpy as np, sys
from astropy.table import Table
t = Table.read(sys.argv[1], format="votable"); m = t[t["source_id"]==6715688452614516736]
n=0; nm=0; nu=0; nmu=0; tr_used=set()
for r in m:
    u = np.ma.filled(r["used_by_agis_al"], False); sd = np.ma.getmaskarray(r["source_dist_to_last_ci"])
    for k in range(len(u)):
        n+=1; nu+=u[k]; nm+=sd[k]; nmu+= (u[k] and sd[k])
        if u[k] and not sd[k]: tr_used.add(r["transit_id"])
print("CCD rows", n, "used_by_agis_al", nu, "masked source_dist_to_last_ci", nm, "used-but-masked", nmu, "transits with >=1 kept CCD", len(tr_used), "transits total", len(m))

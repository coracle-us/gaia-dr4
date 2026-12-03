import sys, types, os, time
for name in ("healpy", "imf", "imf.imf", "reddemcee", "schwimmbad"):
    sys.modules[name] = types.ModuleType(name)
sys.modules["imf.imf"].make_cluster = None
sys.modules["schwimmbad"].MPIPool = None
from pathlib import Path
import numpy as np
from exogaia.data import GaiaAstrometry
from exogaia.leastsq import LeastSquares

SID = 6715688452614516736
X = Path("/private/tmp/claude-501/-Users-mcbee-Documents-GitHub-coracle-gaia-dr4/2bfae8d7-7a94-44a9-b47c-111998a8f19b/scratchpad/xc_toi1130")

def load(verbose=True):
    ga = GaiaAstrometry(primary_mass=(0.71, 0.02), gaia_release="DR4", verbose=verbose)
    ga.data_folder = X / "exodata"
    ga.retrieve_dr4_prerelease(SID, exclude_outliers=True, combine_ccds=False)
    return ga

"""Random test positions for the controls (fixed seeds). No catalogue is read here: these are random points.

single: 20 declinations from -80 to +80 deg, 3 random RAs each (60 positions).
injection: the first of the 3 RAs at each declination (20 positions).
stack: 300 positions isotropic on the sky (uniform RA, uniform sin(dec)), the all-sky distribution expected for
       nearby-star targets.
"""
import numpy as np

DECS = np.linspace(-80.0, 80.0, 20)
N_RA = 3
SEED_SINGLE = 20261213
SEED_STACK = 300300
N_STACK = 300


def single_positions():
    rng = np.random.default_rng(SEED_SINGLE)
    ras = rng.uniform(0.0, 360.0, size=(len(DECS), N_RA))
    out = []
    for di, d in enumerate(DECS):
        for j in range(N_RA):
            out.append((N_RA * di + j, di, round(float(ras[di, j]), 4), round(float(d), 4)))
    return out


def injection_positions():
    return [(di, ra, dec) for (pid, di, ra, dec) in single_positions() if pid % N_RA == 0]


def stack_positions():
    rng = np.random.default_rng(SEED_STACK)
    ra = rng.uniform(0.0, 360.0, N_STACK)
    dec = np.degrees(np.arcsin(rng.uniform(-1.0, 1.0, N_STACK)))
    return np.round(ra, 4), np.round(dec, 4)

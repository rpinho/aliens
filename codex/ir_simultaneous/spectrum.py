from phot import *
from functools import lru_cache
from scipy.spatial import cKDTree
def bb(w,t):
    return np.asarray(w,dtype=float)**(-3)/np.expm1(14387.76877/np.asarray(w)/t)
W,*law=np.loadtxt('g23.csv',delimiter=',').T
RV=np.array([2.3,3.1,4.,5.,5.6])
E=np.r_[np.arange(15)*.025,np.arange(4,31)*.1]
SCREEN=np.log(10)*.4*np.array(law)*RV[:,None]

"""Post-fit diagnostics. No endpoint model is reported on the target."""
from validation import *
import math
def read(path):return list(csv.DictReader(open(path)))
assert all(row['source']!=ID for row in read('controls.csv')+read('validation.csv'))
oldmeth=read('resampling.csv');assert any(float(r['rate'])>.01 for r in oldmeth if r['method']=='gauss' and r['control']=='scramble')
assert any(float(r['rate'])>.01 for r in oldmeth if r['method']=='moment' and r['control']=='scramble')
assert sum(1 for _ in read('original/control_endpoints.csv'))==0
assert all(r['passed']=='1' for r in read('validation_gates.csv'))
rows=read('validation_stars.csv')
target=read('holdout_stars.csv');months=read('holdout_months.csv')
assert all(r['source']==ID for r in target)
def vector(row):return np.array([float(row[k]) for k in ['east','north']])
def summary(m):
    v=[r for r in rows if r['method']==m]
    t=next(r for r in target if r['method']==m)
    months_m=[r for r in months if r['method']==m]
    g=np.linalg.norm(MOTION)
    z=float(t['along']);ct=float(t['across'])
    assert len(v)==67 and len(months_m)==11
    late=[r for r in months_m if r['month']>='2021-01']
    assert len(late)==7 and sum(int(r['n']) for r in late)==44
    err=np.array([float(r['diff_along']) for r in v])
    cross=np.array([float(r['diff_across']) for r in v])
    sig=np.array([float(r['peak_snr']) for r in v])
    assert all(float(r['years'])>=12.5 for r in v)
    assert np.isclose(z,vector(t)@AX)
    return [m,g,z,z/g,ct,z-.5*g,np.sum(abs(err)>=abs(z-.5*g)),np.sum(abs(cross)>=abs(ct)),np.sum(sig>=float(t['peak_snr'])),1-.05**(1/len(v)),np.min([float(r['references']) for r in months_m])]
write('diagnostics.csv','method gaia measured ratio perpendicular half_gap ctrl_ge_gap ctrl_ge_perp ctrl_as_bright binomial_upper95 min_monthly_median_refs',[summary(m) for m in ['gauss','moment']])
# Algebraic counterexample for an unresolved first moment. Position follows
# the star exactly when two fixed sources exchange their share of red light.
s=np.linspace(-650.,900.,10000)
left=.5*(1-s/1100);right=.5*(1+s/1100)
assert min(left)>0 and min(right)>0 and np.max(abs(left*(-1100)+right*1100-s))<1e-10
print('Control exclusions, sample coverage, signed axes, failed gates and two-source degeneracy verified.')

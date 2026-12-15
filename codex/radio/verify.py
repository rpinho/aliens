"""Offline kinematic check using JPL DE441 vectors and published fitted frequencies.
First-order Doppler only. No Astropy, ERFA, or original analysis code."""
from pathlib import Path
from math import cos,sin,acos,radians,degrees,sqrt
from statistics import mean,median
import csv,json

def load(f): return json.loads(Path(f).read_text())
def dot(x,y): return sum(a*b for a,b in zip(x,y))
def norm(x): return sqrt(dot(x,x))
def plus(x,y): return [a+b for a,b in zip(x,y)]
def diff(x,y): return [a-b for a,b in zip(x,y)]
def scale(x,s): return [a*s for a in x]
def scalar_linear_fit(x,y):
 dt=[v-mean(x) for v in x]
 slope=dot(dt,y)/dot(dt,dt)
 return slope,mean(y)-slope*mean(x)
def unit(row):
 a,d=radians(row['ra']),radians(row['decl'])
 return [cos(d)*cos(a),cos(d)*sin(a),sin(d)]
def separation(x,y): return degrees(acos(min(1,max(-1,dot(x,y)))))

reduced=load("signal.json")
records=reduced["HIP54677"]+reduced["HIP103388"]
headers=load('archive.json')
weak=load('weak-meta.json')
assert len(records)==len(headers)==12
for r,h in zip(records,headers):
 assert h['url'].split('/')[-1]==r['scan'] and h['mjd']==r['mjd'] and h['target']==r['target']
n=[unit(h) for h in headers]
t=[(h['mjd']-headers[0]['mjd'])*86400 for h in headers]
freq0=records[0]['track_f']*1e6
df=[r['track_f']*1e6-freq0 for r in records]
constants=Path('horizons.txt').read_text()
for item in ['Solar System Barycenter (0)','DE441','280.160165, 38.433121, .80743','KM-S','ICRF','JDUT','GEOMETRIC']:
 assert item in constants
eph=constants.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
assert len(eph)==36
v=[]
for j,line in enumerate(eph):
 fields=line.split(',')
 assert abs((float(fields[0])-2400000.5-headers[j//3]['mjd'])*86400-144*(j%3))<.001
 # JPL supplies the barycenter relative to Green Bank. Negate for the observatory motion.
 v.append([-float(x) for x in fields[5:8]])
factor=freq0/299792.458
assert all(norm(x)<35 for x in v)
def velocity_hz(tag): return [scale(x,factor) for x in v[tag::3]]
mid=velocity_hz(1)
raw=velocity_hz(0)
start=[dot(diff(raw[6],raw[0]),n[i]) for i in [0,6]]
for z,ref in zip(start,reduced['frame_test']['directions'].values()):
 assert abs(z-ref['shift_if_fixed_in_this_direction_hz'])<1
out=dict(separation_degrees=separation(n[0],n[6]),delta_days=t[6]/86400,
 first_UTC=headers[0]["utc"],second_UTC=headers[6]["utc"],
 later_OFF_separations_degrees=[separation(n[6],n[i]) for i in (7,9,11)],
 first_to_later_offsets_Hz=df[6:],start_shift_Hz=start,
 midpoint_shift_Hz=[dot(diff(mid[6],mid[0]),n[i]) for i in [0,6]],
 later_primary_detection_count=sum(bool(r['hits']) for r in records[6:]))
# Each ON-only linear fit uses only the 3 released track midpoints in that cadence.
def fit(ids):
 x=[t[i]-t[ids[0]] for i in ids]
 slope,intercept=scalar_linear_fit(x,[df[i] for i in ids])
 return slope, lambda sec:intercept+slope*(sec-t[ids[0]])
a,early=fit([0,2,4]); b,late=fit([6,8,10]); b6,_=fit([6,7,8,9,10,11])
out.update(early_ON_slope_Hz_s=a,later_ON_slope_Hz_s=b,later_all_slope_Hz_s=b6,
 later_OFF_error_Hz=[df[i]-late(t[i]) for i in (7,9,11)],
 early_OFF_error_Hz=[df[i]-early(t[i]) for i in (1,3,5)])
# The fixed-direction model f_i = C + (f0/c) v_i dot x has |x| = C/f0 near 1.
# A generous 1.001 covers barycentric scale uncertainty in this first-order model.
# A four-point linear contrast eliminates C and projects away the cross-epoch
# velocity difference. The triangle inequality gives a conservative L-infinity
# lower bound on the frequency perturbations needed to restore consistency.
def certificate(tag,last,df=df,t=t,override=None):
 V=velocity_hz(tag) if override is None else override
 dA=t[4]-t[0];dB=t[last]-t[6]
 A=scale(diff(V[4],V[0]),1/dA);B=scale(diff(V[last],V[6]),1/dB)
 U=scale(plus(A,B),.5)
 D=diff(V[6],V[0])
 k=dot(U,D)/dot(D,D)
 Q=diff(U,scale(D,k))
 w=[-.5/dA+k,.5/dA,-.5/dB-k,.5/dB]
 f=[df[j] for j in [0,4,6,last]]
 S=dot(w,f)
 W=sum(map(abs,w))
 # Numerically validate cancellation and projection using the four original vectors.
 assert abs(sum(w))<1e-15
 assert abs(dot(Q,D))<1e-9
 for j in range(3):
  assert abs(dot(w,[V[i][j] for i in (0,4,6,last)])-Q[j])<1e-11
 lower=(abs(S)-1.001*norm(Q))/W
 return dict(common_timestamp_shift_s=(144*tag if override is None else None),final_scan_1based=last-5,
  first_duration_s=dA,second_duration_s=dB,
  first_endpoint_slope_Hz_s=(df[4]-df[0])/dA,second_endpoint_slope_Hz_s=(df[last]-df[6])/dB,
  expected_own_direction_endpoint_slopes_Hz_s=[dot(A,n[0]),dot(B,n[6])],
  k_per_s=k,contrast_observed_Hz_s=S,contrast_max_abs_Hz_s=1.001*norm(Q),l1_weight_per_s=W,
  required_max_error_Hz=lower,required_error_channels=lower/abs(weak['foff_hz']))
out['only_four_ON']=certificate(1,10)
out['timestamp_sensitivity_ON_Hz']=[certificate(a,10)['required_max_error_Hz'] for a in (0,1,2)]
out['sensitivity_including_last_OFF_Hz']=certificate(1,11)['required_max_error_Hz']
# If the line's frequency varies intrinsically, this kinematic test need not hold.
# Nor does the frequency difference by itself exclude a generic fixed line of sight.
out["all_sky_max_interepoch_shift_Hz"]=norm(diff(mid[6],mid[0]))
# Independent row maxima in the weakest later OFF observation.
assert weak['scan']==records[9]['scan']
with open('weak-rows.csv') as f: peaks=list(csv.DictReader(f))
assert len(peaks)==16
center=weak['fch1_hz']+weak['reference_channel']*weak['foff_hz']
errors=[];times=[];values=[]
for i,row in enumerate(peaks):
 sec=t[9]+(i-7.5)*weak['dt_seconds']
 x=(freq0+late(sec)-center)/weak['foff_hz']
 errors.append(int(row['peak_index_relative_to_center'])-round(x))
 times.append(sec);values.append(int(row['peak_index_relative_to_center'])*weak['foff_hz'])
power=[float(row['median_power']) for row in peaks]
out['weak_OFF']={'rounded_bin_error':errors,'first12_closest_within_one':sum(abs(x)<=1 for x in errors[:12]),
 'last4_closest_within_one':sum(abs(x)<=1 for x in errors[12:]),
 'last4_vs_first12_median_power_ratio':median(power[12:])/median(power[:12]),
 'first12_fitted_Hz_s':scalar_linear_fit(times[:12],values[:12])[0]}
# Use the brightest native bin in each time row. Test both +/-2000 and +/-100 channels.
# Under evenly spaced rows the line-fit center equals the mean row-peak frequency.
centers={}; fraw=df[:]; tn=t[:]; vv=mid[:]
for i in [0,4,6,10]:
 p=load(f"peaks-{i}.json")
 assert p["index"]==i and p["shape"]==[16,4001]
 dt=p["tsamp_s"]; dw=p["foff_hz"]; f0=p["fch1_hz"]+p["reference_channel"]*dw
 x=[(j-7.5)*dt for j in range(16)]
 y=[f0+z*dw-freq0 for z in p["offsets"]]
 row_slope,middle=scalar_linear_fit(x,y)
 actual=(p["start_mjd"]-headers[i]["mjd"])*86400+8*dt
 # Interpolate the three velocities quadratically near mid-scan.
 tau=(actual-144)/144
 assert abs(tau)<.05
 lo,mi,hi=[scale(v[3*i+j],factor) for j in range(3)]
 vv[i]=plus(plus(scale(lo,tau*(tau-1)/2),scale(mi,1-tau*tau)),scale(hi,tau*(tau+1)/2))
 tn[i]+=actual;fraw[i]=middle
 centers[i]=dict(midpoint_from_catalog_s=actual,
  identical_in_narrow_slice=(p["offsets_narrow"]==p["offsets"]),
  first_order_midpoint_frequency_Hz=middle+freq0,
  midpoint_minus_released_Hz=middle-df[i],row_fit_Hz_s=row_slope,
  largest_residual_Hz=max(abs(val-(row_slope*sec+middle)) for sec,val in zip(x,y)))
out["raw_peaks"]=centers
out["raw_only_bound"]=certificate(1,10,fraw,tn,vv)
slopeSensitivity=sum(abs(u) for u in x)/sum(u*u for u in x) * abs(dw)/2
out['compare_raw_drifts']={
 'endpoint_slope_change_per_second_Hz_s2':[(centers[j]['row_fit_Hz_s']-centers[i]['row_fit_Hz_s'])/(tn[j]-tn[i]) for i,j in [(0,4),(6,10)]],
 'single_slope_max_change_if_half_channel_per_row_Hz_s':slopeSensitivity,
 'curvature_max_change_if_half_channel_per_row_Hz_s2':[2*slopeSensitivity/(tn[j]-tn[i]) for i,j in [(0,4),(6,10)]]}
print(json.dumps(out,indent=2))

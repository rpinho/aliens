from audit import *
import pair,coverage
def date(x,i):
 rows=np.stack([x[f'p{j}_16']for j in range(i,i+6)])
 assert np.array_equal(rows[0,[0,5,10,15]],x[f'p{i}_4'])
 m=[h[j]['header']for j in range(i,i+6)]
 assert all(r['tsamp']==18.253611008 and r['foff']==m[0]['foff']and r['fch1']==m[0]['fch1']for r in m)
 df=m[0]['foff']*1e6;f0=m[0]['fch1']*1e6
 j=round((P-f0)/df);center=f0+df*j-P
 times=(np.array([r['tstart']for r in m])-m[0]['tstart'])[:,None]*86400+(np.arange(16)+.5)*m[0]['tsamp']
 z=np.load('panels.npz')
 scores=[];whole=[]
 for k in range(6):
  y=panel(z[str(k)],108)
  b=clip(rows[k,:,4042:4150])
  scores.append(round(corr(y,b,panel_mask(k)),6))
  whole.append(round(corr(y,b,np.ones_like(b,bool)),6))
 aligned=track.normalize(rows)
 win=aligned[:,:,4096-144:4096+145]
 g=track.grids(times)
 ok,per,peak,shift,K=track.search(win[None],g)
 # Direct stationary-standardized broad window check by summing five cells, bypass box.
 values=np.array([[np.mean(np.clip(win[s,k,142+n:147+n],-5,5))for k,n in enumerate(q)]for s,q in enumerate(K[0])])
 assert np.max(abs(values.mean(1)-per[0]))<1e-10
 # Brightest raw bin in the 108-bin plotted span independently of any chosen trajectory.
 f=(np.argmax(rows[:,:,4042:4150],axis=-1)-54)*df+center
 broad=np.polyfit(times.ravel(),f.ravel(),1)
 # Use 2048 frequency windows sampled without replacement in the same data. These overlap.
 rng=np.random.default_rng(4745+i)
 offsets=rng.choice(np.r_[-3950:-300,301:3951],2048,replace=False)
 joint=[]
 for subset in np.array_split(offsets,64):
  a=aligned[:,:,4096+subset[:,None]+np.arange(-144,145)].transpose(2,0,1,3)
  test,ps,ct,dr,_=track.search(a,g)
  joint.append(np.c_[test,ps[:,::2].mean(1),ps[:,1::2].mean(1),subset,subset+ct,dr])
 jc=np.vstack(joint)
 # Independent track summary via time-averaged original panel maxima per scan
 scan_peaks=(rows[:,:,4042:4150].mean(1).argmax(1)-54)*df+center
 picks=jc[jc[:,0]>0,3:]
 if len(picks):
  print('qualifying windows median, min, max (bins)',np.median(picks,0),picks.min(0),picks.max(0))
  print(np.unique(picks[:,1:],axis=0)[:20])
 results={'companion':pair.match(aligned,K),'offsetHitBins':picks.astype(int).tolist(),'whole':whole,'masked':scores,'passedTrack':bool(ok[0]),'scores':per[0].round(4).tolist(),'startHz':round(float(center+peak[0]*df),4),'slopeHzS':round(float(shift[0]*df/(times[-1,-1]-times[0,0])),6),'maximaOLSslopeHzS':round(float(broad[0]),6),'scanPeakHz':scan_peaks.round(2).tolist(),'sameBandOffsetsPassing':int(jc[:,0].sum()),'offsetPeakOnOff':jc[:,1:3].max(0).round(4).tolist()}
 print(i,{k:v for k,v in results.items()if k!='offsetHitBins'})
 return results
def replay():
 out={'otherArchive':coverage.inspect(),'pairs':pair.controls(),'registration':run(),'noiseControls':second_controls(),'trackControls':track.test(),'metadata':checks()}
 x=np.load('slices.npz')
 out['first']=sample(x)
 out['june']=date(x,31)
 out['july']=date(x,48)
 # Verify response sizes and archive file limits. Hash values describe partial reads.
 logs=json.load(open('reads.json'))
 total={}
 for r in h+json.load(open('coord_data.json'))+json.load(open('headers11.json')):
  if 'failed'in r:continue
  for p,n,d in r['reads']:total[r['url'],p,n]=d
 for k,log in logs.items():
  i=int(k[1:].split('_')[0])
  for p,n,d in log:
   assert p>=0 and n>0 and p+n<=h[i]['size'] and len(d)==64
   key=(h[i]['url'],p,n)
   assert total.setdefault(key,d)==d
 out['bytes']=sum(q[2]for q in total)
 print('Unique range payload',out['bytes'])
 Path('results.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':replay()

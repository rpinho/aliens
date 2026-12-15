from frames import *
def run():
 W=wisetable()
 bank={}
 for interp in ('cubic','fourier'):
  bank[interp]={(r['test'][5:],r['source'],r['m']):r for r in read('w/'+interp+'indiv2') if r['test'].startswith('mixed')}
 R=[];det=[]
 for profile in modes:
  records=read(profile)
  for m in modes:
   for split in ['unused','all']:
    data=defaultdict(list)
    for r in records:
     if r['mode']==m and r['split']==split:data[r['case']].append(r)
    assert len(data)>0
    for mw in ('none','gauss','moment'):
     for interp in (['none'] if mw=='none'else ['cubic','fourier']):
      for label in ['null']+geom+['reverse']:
       if mw!='none'and label=='reverse':continue
       sel=[r for r in data[label]if mw=='none'or r['source']in W]
       Y=arr(sel,'H');T=arr(sel,'T');C=arr(sel,'C')
       if mw!='none':
        y=[]
        for r,clock,c in zip(sel,T,C):
         s=r['source'];A,B,r0=W[s];j=int(mw=='moment')
         eta=A[j,0];d=B[j,0]
         if label!='null':
          p=bank[interp]['fixed'if label.startswith('gain')else label,s,mw]
          assert abs(float(p['before'])-eta)<1e-6
          eta=float(p['actual']);d=.001*float(p['disp_u'])
         y.append(.6*eta+.4*(d-c)/(clock-r0))
        Y=np.array(y)
       n=len(Y);hits=int(np.sum(Y>.5));bright=arr(sel,'snr')>=np.median(arr(sel,'snr'))
       if label=='null':fp=hits
       for q,v in zip(sel,Y):
        det.append(dict(profile=profile,m=m,split=split,mw=mw,interp=interp,case=label,source=q['source'],score=v))
       R.append(dict(profile=profile,m=m,split=split,mw=mw,interp=interp,case=label,n=n,hit=hits,fp=fp,loss=n-np.isfinite(Y).sum(),med=np.nanmedian(Y),rate=hits/n,n_bright=np.sum(bright),hit_bright=np.sum(Y[bright]>.5),pass85=int(n>=30 and fp/n<=.05 and hits/n>=.85),pass95=int(n>=30 and fp/n<=.05 and hits/n>=.95)))
 save('trials',R);save('scores',det)
 out=[]
 for m in modes:
  for split in ['unused','all']:
   for mw in ('none','gauss','moment'):
    v=[r for r in R if r['split']==split and r['mw']==mw and r['m']==m]
    get=lambda names,col:min(r[col]for r in v if r['case']in names)
    assert len(set(r['n']for r in v))==1
    out.append(dict(m=m,split=split,mw=mw,n=v[0]['n'],fp=v[0]['fp'],null=v[0]['fp']/v[0]['n'],fixed=get(['fixed'],'rate'),allow=get(['fixed'],'pass85'),firm=get(['fixed','gain90','gain110'],'pass95'),gain_min=get(['gain90','gain110'],'rate'),geometry_min=get(geom,'rate')))
 save('gate',out)
if __name__=='__main__':run()

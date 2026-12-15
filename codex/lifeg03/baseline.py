from gather import *
def main():
 # Need Oct 21 early UTC for the last part of the widest envelope.
 q=query(2460969.5,2460970.5);query('2025-10-21','2025-10-22');save('tail',q)
 who=json.load(open(folder/'selected.json'))
 if q:
  who['2']=sorted(set(who['2'])|{r[2]for r,x in zip(q,bjd([float(z[3])for z in q]))if abs(x-T-2*P)<.4415+2*dp})
 for key,v in who.items():
  n=int(key);t=T+n*P
  l=Time(dates[n][0]).jd;r=l+(3 if n==2 else 2)
  out=[]
  for obs in v:
   out+=query(float(t-20.1),float(l),obs)+query(float(r),float(t+20.1),obs)
  save('base'+key,out);(folder/'baselist.json').write_text(json.dumps(log,indent=1))
if __name__=='__main__':main()

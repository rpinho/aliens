import requests
for i in [1,2]:
 url=f"https://wise2.ipac.caltech.edu/docs/release/allsky/expsup/sec4_4h.html"
 u=f'https://wise2.ipac.caltech.edu/docs/release/allsky/expsup/figures/RSR-W{i}.txt'
 r=requests.get(u,timeout=15)
 print(r.status_code,len(r.content),r.content[:120]); 
 if r.status_code==200:open(f"W{i}.txt","wb").write(r.content)

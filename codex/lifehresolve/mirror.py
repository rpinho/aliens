from koa import q
from search import fetch
tasks={}
for name in ('las','vhs'):
 u,p=q[name]
 for m,k in [('cds','https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync'),('alt','https://tapvizier.u-strasbg.fr/TAPVizieR/tap/sync')]:
  tasks[m+name]=(k,p)
for name,tbl in [('VHS','II/367'),('LAS','II/319')]:
 tasks[name]=('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',{'-source':tbl,'-c':'43.548273 +5.882712','-c.rs':'120','-out.max':'5'})
if __name__=='__main__':fetch(tasks)

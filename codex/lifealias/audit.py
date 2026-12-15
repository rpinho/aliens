import gather as g
import csv
for cycle,t in [(-1,2457434),(1,2460026)]:
 g.entries=[]
 d=g.collect(t-2.,t+2.)
 for x,data in [('check',[['r','name','observer','jd','date','mag','err','band','type']]+d),('sha',[['a','b','n','sha256']]+g.entries)]:
  with open(x+str(cycle)+'.csv','w')as f:csv.writer(f,lineterminator='\n').writerows(data)
 print('rows',len(d))

import focus as f
f.log=[]
d=f.collect('UJHA',2460009.5,2460023.5)+f.collect('UJHA',2460026.5,2460040.5)
for file,data in [('base23.csv',[['r','name','observer','jd','date','mag','err','band','type']]+d),('source23.csv',[['url','sha256','rows']]+f.log)]:
 with open(file,'w')as h:f.csv.writer(h,lineterminator='\n').writerows(data)

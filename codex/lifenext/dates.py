from historical import *
if __name__=='__main__':
 dates=[dt.datetime(2019,8,19)+dt.timedelta(days=j)for j in range(32)]
 pairs=[(x,y)for x,y in zip(dates,dates[1:]) if not dt.datetime(2019,9,1)<=x<dt.datetime(2019,9,7)]
 with concurrent.futures.ThreadPoolExecutor(3)as pool:subs=list(pool.map(take,pairs))
 raw={r['id']:r for sub in subs for r in sub if r['INSTRUME'] in ['kb81','kb55'] and r['FILTER'] in ['gp','rp']}
 Path('../dates.json').write_text(json.dumps(list(raw.values())))
 Path('dates.json').write_text(json.dumps([summarize(r)for r in raw.values()],indent=1))

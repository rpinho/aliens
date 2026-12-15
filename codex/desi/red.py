from get import *
import csv
with open('targets.csv') as f:rows=list(csv.DictReader(f))
req=[next(urls(dict(r,cam=b),['cframe'])) for r in rows if r['hp'] in ['18027','31402'] for b in 'r']
with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(get, req))

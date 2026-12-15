from pathlib import Path
import requests,concurrent.futures
urls={'data':'https://www.aavso.org/data-download','web':'https://www.aavso.org/webobs','lcg':'https://www.aavso.org/LCGv2/','archive':'https://archive.aavso.org/access-data-section/','webobs':'https://app.aavso.org/webobs/','obs':'https://www.aavso.org/observation/search/','portal':'https://apps.aavso.org/'}
def get(k):
 try:
  r=requests.get(urls[k],timeout=20)
  print(k,r.status_code,r.url[:110],len(r.content),r.text[:55]);Path('../'+k+'.html').write_bytes(r.content)
 except Exception as e:print(k,type(e).__name__)
with concurrent.futures.ThreadPoolExecutor(3)as pool:list(pool.map(get,urls))

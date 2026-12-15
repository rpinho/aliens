import json,requests
from concurrent.futures import ThreadPoolExecutor
r=next(r for r in json.load(open('HIP113368.json'))['data'] if 'fine.h5'in r['url'])
urls=[r['url'],r['url'].replace('http:','https:'),r['url'].replace('http://blpd8.ssl.berkeley.edu','https://bldata.berkeley.edu')]
def get(u):
 try:
  with requests.get(u,headers={'Range':'bytes=0-65535'},stream=True,timeout=(7,18))as resp:
   print(resp.status_code,resp.url,resp.headers.get('Content-Range'),resp.raw.read(75),flush=True)
 except Exception as e: print(str(e)[:200])
with ThreadPoolExecutor(3)as p:list(p.map(get,urls))

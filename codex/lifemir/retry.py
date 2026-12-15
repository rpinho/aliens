from search import *
import requests
def run(key):
 name,query=q[key]
 p=Path(f'archive/{key}.csv')
 if p.exists():return get(key)
 url=services[name]+'?'+urllib.parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=query))
 try:
  r=requests.get(url,timeout=55);print(key,r.status_code,r.text[:360],flush=True);r.raise_for_status();assert b'ERROR' not in r.content[:200];p.write_bytes(r.content)
  return get(key)
 except Exception as e:return dict(key=key,url=url,error=str(e))
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(5)as pool: out=list(pool.map(run,[k for k in q if k.startswith(('irsa','frames','akari','allwise','gaia'))]))
 Path('retry.json').write_text(json.dumps(out,indent=1))

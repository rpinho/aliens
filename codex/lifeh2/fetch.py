from input import *
import requests
web='https://asassn-v3.ifa.hawaii.edu/v3/'
id0='5628404318169472'
def pull(url,name):
 p=folder/name
 if not p.exists():
  response=requests.get(web+url,timeout=40)
  print(response.status_code,len(response.content),name)
  response.raise_for_status()
  p.write_bytes(response.content)
 return p
if __name__=='__main__':
 s=pull('stars/gaia/dr3/'+id0,'resolve.json')
 print(s.read_text()[:350])
 q=json.loads(s.read_text())['matches']
 assert len(q)==1 and q[0]['quality']=='unique'
 ref=str(q[0]['star_id'])
 pull('stars/'+ref,'summary.json')
 pull('stars/'+ref+'/lc?format=csv','patrol.csv')

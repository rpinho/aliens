from search import *
import csv
def matrix():
 jobs={}
 for r in csv.DictReader(open('queries/twomass')):
  url=r['access_url']
  if url.endswith('.fits.gz'):jobs[url.split('/')[-1]]=(url,{})
 for r in csv.DictReader(open('queries/cpapir')):
  if 'SCIRED' in r['access_url']:
   jobs[r['obs_id']]=('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/datalink',dict(ID=r['access_url']))
 return jobs
if __name__=='__main__':fetch(matrix())

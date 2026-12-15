import csv,requests,html,re,time,hashlib
from pathlib import Path
base='https://apps.aavso.org/v2/data/search/photometry/?target=KIC+8462852&start_date=2026-09-01&end_date=2026-12-01'
def parse(f):
 s=f.read_text()
 rows=[]
 for tr in re.findall(r'<tr\b[^>]*>(.*?)</tr>',s,re.S):
  d=[html.unescape(re.sub(r'<[^>]+>','',e)).strip() for e in re.findall(r'<td\b[^>]*>(.*?)</td>',tr,re.S)]
  if d and 'KIC 8462852' in d:assert len(d)==9;rows.append(d)
 return rows

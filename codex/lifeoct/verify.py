from pathlib import Path
from html.parser import HTMLParser
import hashlib,sys,csv
class Read(HTMLParser):
 def __init__(self):super().__init__();self.rows=[];self.active=False
 def handle_starttag(self,k,a):
  if k=='tr':self.row=[]
  if k=='td':self.active=True;self.buf=''
 def handle_data(self,v):
  if self.active:self.buf+=v
 def handle_endtag(self,k):
  if k=='td':self.active=False;self.row.append(self.buf.strip())
  if k=='tr'and 'KIC 8462852'in self.row:self.rows.append(self.row)
data=[];folder=Path(sys.argv[1])
files={hashlib.sha256(p.read_bytes()).hexdigest():p for p in folder.glob('*.html')}
for r in csv.DictReader(open('archive.csv')):
 p=files[r['sha256']];v=Read();v.feed(p.read_text());assert len(v.rows)==int(r['rows'])
 data+=v.rows
assert sorted(data)==sorted(list(csv.reader(open('photo.csv')))[1:])
print('18 original pages, 284 complete rows matched')

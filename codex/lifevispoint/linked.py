from more import *
from xml.etree import ElementTree as ET
def downloads():
 for i in range(4):
  links=[f.text for f in ET.parse(f'raw/links{i}').findall('.//{*}TD') if f.text and f.text.startswith('https:')]
  for u in links:
   if u.endswith('.NL'):yield 'nl'+str(i),u
   if i==3 and 'Raw2Raw' in u:yield 'cal3',u
if __name__=='__main__':
 for z in downloads():fetch(z)

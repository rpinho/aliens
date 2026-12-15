from search import *
import re
q={p.name+'.fits':('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync',dict(ID=re.search('value="(cadc:OMM/[^"]+fits)"',p.read_text())[1],POS='CIRCLE 43.46 5.86 0.13'))for p in path.glob('C*')if '.'not in p.name}
q['field']=('https://irsa.ipac.caltech.edu/SIA',dict(COLLECTION='twomass_allsky',POS='circle 43.548273 5.882712 0.7',BAND='2.07e-6 2.26e-6',RESPONSEFORMAT='CSV'))
q['back']=tap('mast',"SELECT COUNT(*) AS n FROM ivoa.obscore WHERE s_ra BETWEEN 83 AND 84 AND s_dec BETWEEN -5.8 AND -5 AND obs_collection='JWST'")
if __name__=='__main__':fetch(q)

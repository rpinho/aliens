from fetch import *
q={}
for tag,ra,dec in [('t',R,D),('ctrl',266.41683,-29.00781)]:
 q[tag+'heritage']=('https://sha.ipac.caltech.edu/applications/Spitzer/SHA/servlet/DataService',dict(RA=ra,DEC=dec,SIZE=.12,VERB=3,DATASET='ivo://irsa.ipac.spitzer.level2'))
 q[tag+'ukidss']=('https://vizier.cds.unistra.fr/viz-bin/asu-tsv',{'-source':'II/319/las9','-c':f'{ra} {dec}','-c.rs':30,'-out.max':10})
 q[tag+'siaIR']=('https://irsa.ipac.caltech.edu/SIA',dict(POS=f'CIRCLE {ra} {dec} 0.005',BAND='3e-6 5e-6',FACILITY='Spitzer Space Telescope',RESPONSEFORMAT='CSV',MAXREC=15))
q['refukidss']=('https://vizier.cds.unistra.fr/viz-bin/asu-tsv',{'-source':'II/319/las9','-c':'180.5 1.2','-c.rs':150,'-out.max':10})
Path('ancillary.json').write_text(json.dumps(fetch(q),indent=2))

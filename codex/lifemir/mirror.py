from epochs import *
for j,(ra,dec) in enumerate(points):
 tasks[f'mastproof{j}']=f"SELECT COUNT(*) AS n FROM ivoa.obscore WHERE obs_collection='JWST' AND {box} AND CONTAINS(POINT('ICRS',{ra},{dec}),s_region)=1"
with concurrent.futures.ThreadPoolExecutor(3)as pool:out=list(pool.map(save,[f'mastproof{i}'for i in range(3)]))
Path('mastproof.json').write_text(json.dumps(out,indent=1))

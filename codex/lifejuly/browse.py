from get import *
def ex():
 z=folder/'baaq.html'
 s=z.read_text()
 checked=[a for a in re.findall('<input[^>]*>',s) if 'checked="checked"'in a]
 d=[(re.search('name="([^"]*)"',q)[1],re.search('value="([^"]*)"',q)[1])for q in checked]
 print(d)
 d+=[('par_object_id','KIC 8462852'),('object_type','All'),('data_download','download'),('start_date_jd','2459760.5'),('end_date_jd','2459791.5'),('start_date_ut','01/07/2022'),('end_date_ut','01/08/2022')]
 r=requests.post('https://britastro.org/photdb/data_table.php',data=d,timeout=30)
 print(r.status_code,len(r.content));r.raise_for_status();(folder/'baa.csv').write_bytes(r.content)
if __name__=='__main__':ex()

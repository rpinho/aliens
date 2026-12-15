from match import *
from gaialink import download
if __name__=='__main__':
 download('matched',','.join(v['source_id']for v in select()[:32]))

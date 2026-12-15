from pack import *
def prepare(base):
 ims=list(csv.DictReader(open('images.csv')))
 items=json.load(open('raw.json'))
 patches=[]
 # Test positions at fixed on-sky displacements, keeping finite off-chip and masked data separate.
 for item,row in zip(items,ims):
  path=base/item['file']
  h=fits.getheader(path);w=WCS(h);a=fits.getdata(path)
  x,y=[int(round(float(row[k])))for k in ['x','y']]
  patch=np.full((133,133),np.nan,np.float32)
  x0=max(0,x-66);x1=min(a.shape[1],x+67)
  y0=max(0,y-66);y1=min(a.shape[0],y+67)
  patch[y0-y+66:y1-y+66,x0-x+66:x1-x+66]=a[y0:y1,x0:x1]
  patches.append(patch)
 np.savez_compressed('blank.npz',a=patches)
if __name__=='__main__':prepare(Path(sys.argv[1]))

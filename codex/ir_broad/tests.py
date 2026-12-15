import unittest
from continuum import *
class Pipeline(unittest.TestCase):
    def test_match(self):
        choices=neighbors(ID,REF+[ID])
        self.assertEqual(len(choices),12)
        self.assertNotIn(ID,choices)
        self.assertNotIn(ID,REF)
        self.assertRaises(RuntimeError,measure,True,False)
        self.assertRaises(RuntimeError,cut,Path('.'),Path('.'),True,False)
        self.assertAlmostEqual(coords(ID)[2]*3,6.6046,2)
        self.assertEqual(neighbors(ID,choices[:7]),[])
    def test_truth(self):
        a={}
        for d in BANDS:
            w=np.linspace(*RANGES[d],12)
            a[d]=np.array([w,7*bb(w,4500),9*bb(w,4500),np.full(12,80),np.repeat([1,2,3],4)]).T
        for g in [0,1,2,3]:
            r=reduce_star(a,group=g)
            np.testing.assert_allclose(r,np.ones((2,3)),atol=1e-9)
            self.assertFalse(score(r).any())
        q=reduce_star(a,action=mix(800,.5))
        self.assertTrue(score(q).all())
        self.assertAlmostEqual(mix(800,.5)(6,4.70),2.)
        self.assertFalse(score(np.array([1.,1.18,2.])))
        self.assertFalse(score(np.array([1.,1.8,1.35])))
        self.assertTrue(score(np.array([1.,1.19,1.36])))
        self.assertTrue(score(reduce_star(a,action=lambda b,w:np.full(len(w),.7 if b==3 else 1.))).all())
        self.assertFalse(score(reduce_star(a,action=lambda b,w:np.full(len(w),2. if b==6 else 1.))).any())
        a[3]=a[3][:2]
        self.assertIsNone(reduce_star(a,group=1))
    def test_flags(self):
        z=np.zeros((6,9,9));z[:,4,4]=35;z[4,4,4]=7.99
        f=np.full(z.shape,(1<<21)|(1<<12),dtype='i8')
        f[1,4,4]|=1;f[2,ring]|=1;f[3,:,:]|=1;f[5,2,2]|=1
        np.testing.assert_array_equal(quality(z,f,np.ones_like(z))[0],[True,False,False,False,False,False])
    def test_field(self):
        if not Path('field.npz').exists():self.skipTest('prior to comparison')
        z=np.load('field.npz')
        self.assertEqual(list(z['keys']),REF)
        self.assertEqual(set(z['meta'][:,8]),set(BANDS))
        for row in csvrows('control_neighbors.csv'):
            self.assertNotEqual(row['source'],row['peer'])
            self.assertNotIn(ID,[row['source'],row['peer']])
        if Path('object.npz').exists():
            for p in ['render.json','decision.json']:self.assertTrue(json.loads(Path(p).read_text())['open'])
            self.assertEqual(list(np.load('object.npz')['keys']),[ID])
            self.assertTrue(all(r['peer']!=ID for r in csvrows('holdout_neighbors.csv')))
            cases=[r for r in csvrows('holdout_photometry.csv') if r['normalization_K']=='4500' and r['season']=='0' and r['color_only']=='0']
            self.assertEqual({r['mode'] for r in cases},set(MODES))
            self.assertEqual(all(int(r['positive']) for r in cases),json.loads(Path('result.json').read_text())['positive_both'])
def csvrows(path):
    with open(path)as f:return list(csv.DictReader(f))
if __name__=='__main__':unittest.main()

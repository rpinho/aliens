import unittest
from binary import sequence,colors,evaluate
from physics import *
class Checks(unittest.TestCase):
    def test_blind(self):
        self.assertNotIn(ID,observations(False))
        for p in ['field_binary.csv','field_anchors.csv','field_single.csv']:
            self.assertFalse(any(r['source']==ID for r in rows(p)))
        if Path('object.csv').exists():
            self.assertTrue(permitted('single')and permitted('binary'))
            self.assertEqual(set(observations(True)),{ID})
    def test_photometry(self):
        w=optics()
        a=fits.getdata('raw/vega.fits',1)
        v=np.interp(W,a['WAVELENGTH']*1e-4,a['FLUX'])
        np.testing.assert_allclose(w@v,np.ones(5),rtol=1e-8)
        self.assertTrue(np.all(np.diff(W[np.argmax(w,axis=1)])>0))
        np.testing.assert_allclose(factors([.55])[:,0,0],0)
        np.testing.assert_allclose(factors([.55])[:,-1,0],.35*RV,rtol=.035)
        self.assertTrue(np.all(factors([2.,4.7])[:,-1,0]>factors([2.,4.7])[:,-1,1]))
    def test_models(self):
        f,c,p=library('planck')
        k=np.flatnonzero(p=='planck_4500')[0]
        a=next(iter(observations(False).values()))
        idx=(np.array([k]),np.array([1]),np.array([0]))
        np.testing.assert_allclose(predictions('planck',idx,a),np.ones((1,3)),rtol=1e-5)
        self.assertLess(c[k,1,0,0],c[k,1,14,0])
        self.assertTrue(positive(np.array([1.,1.26,1.26])))
        self.assertFalse(positive(np.array([2.,1.25,1.5])))
        self.assertFalse(positive(np.array([2.,1.5,1.25])))
    def test_components(self):
        z=sequence();m,c=colors()
        self.assertEqual(len(z),64)
        self.assertAlmostEqual(m[len(z),0]-m[0,0],-2.5*np.log10(2))
        self.assertAlmostEqual(c[len(z),0],c[0,0])
        self.assertLess(c[0,0],c[len(z)-1,0])
    def test_outputs(self):
        for p in ['single','binary']:
            self.assertTrue(permitted(p))
            for r in rows(p+'_gate.csv'):
                if r['case']in ['observed','scramble','direct','pairs']:self.assertLess(float(r['positive']),.05)
        if Path('holdout_single.csv').exists():
            for r in rows('holdout_single.csv'):
                ratio=np.array([float(r['D'+str(d)])/float(r['upper'+str(d)])for d in range(4,7)])
                self.assertEqual(bool(int(r['flag'])),positive(ratio))
                self.assertGreaterEqual(float(r['best_factor'])+1e-6,ratio.max())
if __name__=='__main__':unittest.main()

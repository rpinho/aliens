import unittest
from witness import *
from scipy.optimize import minimize_scalar
class Test(unittest.TestCase):
    def test_optical_closed(self):
        self.assertEqual(json.loads(Path('gates.json').read_text()),[])
        self.assertRaises(RuntimeError,windows,True)
        self.assertFalse(Path('target_windows.csv').exists())
        self.assertTrue(all(q['source']!=ID for q in read('control_windows.csv')))
        self.assertFalse(json.loads(Path('fixed.json').read_text())['open'])
    def test_time(self):
        self.assertTrue(adjacent(100.25,100.27,100.29))
        self.assertFalse(adjacent(100.25,100.27,100.37))
        self.assertFalse(adjacent(100.25,100.21,100.31))
        self.assertFalse(adjacent(100.,99.99,100.01))
    def test_color(self):
        g,r=convert([0,14.11,-.11],[0,12.89,.11])
        np.testing.assert_allclose([g,r],[14.,13.])
        np.testing.assert_allclose(magnitudes(np.array([3.631e6])),0.)
    def test_optimization(self):
        rng=np.random.default_rng(174)
        f=np.exp(rng.normal(size=4));grid=rng.normal(size=(40,4))
        fit=fitshape(grid,f)
        a=min(minimize_scalar(lambda t:max(abs(np.log(f)-row-t)),bounds=(-10.,10.),method='bounded',options={'xatol':1e-11}).fun for row in grid)
        np.testing.assert_allclose(max(abs(fit)),a,atol=1e-6)
        np.testing.assert_allclose(fit,fitshape(grid,f*37.),atol=1e-9)
    def test_intervals(self):
        w=np.array([[.86,3.1],[1.25,4.05],[2.12,4.70]])
        S,K=model(w)
        y=np.log(np.ones((3,2)))-S
        self.assertEqual(y[0,0].shape,K[0,0].shape)
        k=K[0,1];yy=np.array([1.,2.,3.])[:,None]-k*.7
        s,e=witness(yy,k,3.)
        self.assertEqual(s.shape,(3,))
        self.assertLessEqual(abs(yy+k*e[:,None]-s[:,None]).max(),tol+1e-9)
        self.assertAlmostEqual(check_lp(yy,k,3.,tol),np.ptp(s))
    def test_reconstruct(self):
        meta=json.loads(Path('witness.json').read_text())
        z,i,w,f,S,K,y=parseobs(inputs(True)[ID])
        r=read('history.csv')
        self.assertEqual(len(r),53)
        s=np.array([float(a['log_scale'])for a in r])
        e=np.array([float(a['E'])for a in r])
        logf=S[meta['shape_index'],0]+s[:,None]-e[:,None]*K[0,meta['Rv_index']]
        self.assertLessEqual(abs(logf-np.log(f)).max(),tol+1e-7)
        for a in r:
            for b in ['g','r']:self.assertLessEqual(float(a['bright_'+b]),float(a['predicted_'+b]))
    def test_sensitivity(self):
        rows=read('prediction_bounds.csv')
        vals=[float(a['minimum_delta_g'])for a in rows]
        self.assertTrue(np.all(np.diff(vals)<=0))
        self.assertGreater(vals[2],.8);self.assertLess(vals[3],0)
if __name__=='__main__':unittest.main()

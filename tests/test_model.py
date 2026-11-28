import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from model import Order, simulate, demand, WINDOW
from analyse import quantile

class ModelChecks(unittest.TestCase):
    def test_seed7_hand_reconciliation(self):
        orders=demand(7)
        for scenario,receipt,queue,setup in [('Current',301,23,21),('Shorter setup',264,0,7)]:
            batches,events=simulate(orders,scenario)
            self.assertEqual(batches[2],(3,129,129,receipt,1))
            intervals={k:z-a for b,s,k,a,z in events if b==3 and s=='coating'}
            self.assertEqual(intervals,dict(queue=queue,setup=setup,process=40,rework=18))

    def test_cap_holds_fifth_simultaneous_order(self):
        orders=[Order(i,0,(10,10,10),0,0) for i in range(5)]
        batches,events=simulate(orders,'Capped release')
        self.assertEqual(batches[4][2],batches[0][3])
        self.assertEqual([e[-1] for e in events if e[1:3]==('planning','release_hold')][-1],64)

    def test_cutoff_and_incomplete(self):
        orders=[Order(1,WINDOW-64,(10,10,10),0,0),Order(2,WINDOW-1,(10,10,10),0,0)]
        batches,_=simulate(orders,'Current')
        self.assertEqual(batches[0][3],WINDOW)
        self.assertGreater(batches[1][3],WINDOW)
        self.assertEqual(sum(b[3]<=WINDOW for b in batches),1)
        self.assertEqual(quantile([0,10],.9),9)

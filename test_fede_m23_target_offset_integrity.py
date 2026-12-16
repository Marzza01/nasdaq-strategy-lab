"""Exact geometry and mutual consistency of all M3 target paths."""
import unittest
from copy import deepcopy
from fede_m23_target_offset_review import review, M2_TFS, M3_TFS
from test_fede_m23_target_offset_review import fixture, seal


class OffsetIntegrityTests(unittest.TestCase):
    def test_near_far_evidence_outside_tp(self):
        for side in (-1,1):
            for native in (False,True):
                for tf in (('30',)+M3_TFS if native else M3_TFS)[:-1]:
                    a=fixture('M3',side,-5,native)
                    lo,hi=sorted((400+side*17,400+side*19))
                    z=dict(zone_id='between',lower_ticks=lo,upper_ticks=hi,path_overlap_ticks=2,declared_role=None)
                    n=a['paths']['entry_to_destination_near']['timeframes'][tf]['zones']
                    f=a['paths']['entry_to_destination_far']['timeframes'][tf]['zones']
                    n.append(deepcopy(z));f.append(deepcopy(z));review(seal(a))
                    f[-1]['declared_role']='different'
                    with self.subTest(side=side,native=native,tf=tf),self.assertRaisesRegex(ValueError,'evidence changed'):review(seal(a))
                    f.pop()
                    with self.assertRaisesRegex(ValueError,'membership'):review(seal(a))

    def test_exact_tick_and_coverage_types(self):
        for model,native in (('M2',False),('M3',False),('M3',True)):
            tf='1' if model=='M2' else '60'
            id_key='reference_id' if model=='M2' else 'zone_id'
            for key in ('anchor_ticks','distance_ticks'):
                a=fixture(model,1,2,native);p=a['paths']['entry_to_declared_tp'];p[key]=float(p[key])
                with self.subTest(model=model,key=key),self.assertRaises(ValueError):review(seal(a))
            for field,value in (('lower_ticks',402.0),('upper_ticks',406.0),('path_overlap_ticks',4.0),(id_key,''),(id_key,1)):
                a=fixture(model,1,2,native)
                for p in a['paths'].values():p['timeframes'][tf]['zones'][0][field]=value
                with self.subTest(model=model,field=field,value=value),self.assertRaises(ValueError):review(seal(a))
            a=fixture(model,1,2,native);a['paths']['entry_to_declared_tp']['timeframes'][tf]['complete_bars']=4.0
            with self.assertRaisesRegex(ValueError,'coverage'):review(seal(a))
        a=fixture('M2',1,2);a['directional_offset_ticks']=2.0
        with self.assertRaisesRegex(ValueError,'offset'):review(seal(a))
        a=fixture('M3',1,2,True);a['observation_cadence_seconds']=30.0
        with self.assertRaisesRegex(ValueError,'cadence'):review(seal(a))


if __name__=='__main__':unittest.main()

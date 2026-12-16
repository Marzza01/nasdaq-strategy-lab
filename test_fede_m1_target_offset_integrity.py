"""M1 path membership and strict tick/coverage validation."""
import unittest
from fede_m1_target_offset_review import review, digest, TFS
from fede_local_journal_store import digest as journal_digest
from test_fede_m1_target_offset_review import fixture, reseal


class OffsetIntegrityTests(unittest.TestCase):
    def test_missing_zone_in_geometrically_intersecting_path(self):
        for side in (-1,1):
            for tf in TFS:
                for offset,key in ((2,'entry_to_reference'),(-2,'entry_to_declared_tp')):
                    a=fixture(side,offset)
                    a['paths'][key]['timeframes'][tf]['zones'].pop(0)
                    with self.subTest(side=side,tf=tf,offset=offset),self.assertRaisesRegex(ValueError,'membership'):
                        review(reseal(a))

    def test_strict_coverage(self):
        for n,flag in ((-1,False),(True,False),(2,True),(3,False),(4.0,True)):
            a=fixture(1,2,flag)
            for p in a['paths'].values():p['timeframes']['1']['complete_bars']=n
            with self.subTest(n=n,flag=flag),self.assertRaisesRegex(ValueError,'coverage'):
                review(reseal(a))
        a=fixture(1,2);a['paths']['entry_to_declared_tp']['timeframes']['1']['complete_bars']=4.0
        with self.assertRaisesRegex(ValueError,'coverage'):review(reseal(a))

    def test_exact_tick_types_and_reference_identity(self):
        for field,value in (('lower_ticks',402.0),('upper_ticks',406.0),('path_overlap_ticks',4.0),('reference_id',''),('reference_id',1)):
            a=fixture(1,2)
            for p in a['paths'].values():p['timeframes']['1']['zones'][0][field]=value
            with self.subTest(field=field,value=value),self.assertRaises(ValueError):review(reseal(a))
        for key in ('anchor_ticks','distance_ticks'):
            a=fixture(1,2);p=a['paths']['entry_to_declared_tp'];p[key]=float(p[key])
            with self.subTest(key=key),self.assertRaises(ValueError):review(reseal(a))

    def test_canonical_unicode_and_valid_geometry(self):
        for side in (-1,1):
            for offset in range(-19,21):
                a=fixture(side,offset);a['record_id']='referencia ñ / Δ'
                a['attachment_sha256']=journal_digest({k:v for k,v in a.items() if k!='attachment_sha256'})
                r=review(a)
                self.assertEqual(r['review_sha256'],journal_digest({k:v for k,v in r.items() if k!='review_sha256'}))
                self.assertEqual(r['directional_offset_ticks'],offset)
                self.assertFalse(r['execution_authorized'])
                self.assertEqual(digest(a),journal_digest(a))


if __name__=='__main__':unittest.main()

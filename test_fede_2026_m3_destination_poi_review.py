import unittest,json
from datetime import datetime,timedelta,timezone
from fede_2026_m3_destination_poi_review import inventory,review,build,PUBLIC

T=datetime(2025,1,14,14,tzinfo=timezone.utc)
def at(i):return T+timedelta(minutes=i)
def stamp(i):return at(i).isoformat()
def fixture(side=1):
    values=[(99,100,98,99),(100,113,99,112),(112,114,104,111),
       (111,112,110,111),(108,109,106,107),(106,107,102,103),
       (103,106,102,105),(105,106,104,105)]
    if side==-1:values=[(300-o,300-l,300-h,300-c) for o,h,l,c in values]
    bars=[dict(zip(("open","high","low","close"),x),timestamp=at(i)) for i,x in enumerate(values)]
    return dict(bars=bars,decision=at(8),direction=side,tfs=(1,),point=108 if side==1 else 192)
def selection(i,direction,chosen):
    return dict(zone_id=f"1:{stamp(i)}:{direction}",selected_at=at(chosen),available_at=at(chosen),
      rationale="synthetic manual role",evidence_ref="synthetic")

class M3DestinationTests(unittest.TestCase):
    def test_roles_and_original_zone_direction(self):
        for side in (1,-1):
            q=fixture(side)
            r=review(**q,selections={"reaction":selection(3,side,3),"destination":selection(6,-side,6)})
            self.assertEqual(r["status"],"manual_geometry_consistent")
            self.assertEqual(r["roles"]["reaction"]["zone"]["native_return_geometry"]["first_overlap"],stamp(6))
            dest=r["roles"]["destination"]["zone"]
            self.assertTrue(dest["unreached_ahead"])
            self.assertEqual(dest["relation_to_point"],"contains")
            self.assertEqual(dest["direction"],-side)
            self.assertIsNone(r["source_tp_selected"])
            self.assertFalse(r["execution_authorized"])
    def test_near_threshold_without_range_contact(self):
        q=fixture();q["bars"][6].update(open=111,high=112,low=111,close=111)
        _,zs=inventory(**q);z=next(z for z in zs if z["id"]==selection(6,-1,6)["zone_id"])
        self.assertIsNone(z["destination_approach"]["first_overlap"])
        self.assertEqual(z["destination_approach"]["first_near_threshold"],stamp(7))
        self.assertEqual(z["destination_approach"]["first_far_threshold"],stamp(7))
        self.assertFalse(z["unreached_ahead"])
    def test_partial_touch_and_late_selection(self):
        q=fixture();q["bars"][6]["high"]=108
        sel=selection(6,-1,7)
        r=review(**q,selections={"destination":sel})
        self.assertIn("destination_previously_reached",r["blockers"])
        self.assertIn("destination_not_unreached_ahead_at_cutoff",r["blockers"])
        self.assertIsNotNone(r["roles"]["destination"]["through_selection"]["first_overlap"])
        self.assertIsNone(r["roles"]["destination"]["zone"]["destination_approach"]["first_far_threshold"])
    def test_unresolved_roles_and_same_zone(self):
        q=fixture();r=review(**q,selections={})
        self.assertEqual(r["blockers"],["reaction_unresolved","destination_unresolved"])
        x=selection(6,-1,6)
        r=review(**q,selections={"reaction":x,"destination":x})
        self.assertIn("same_zone_selected_for_both_roles",r["blockers"])
        self.assertIn("reaction_contact_unobserved",r["blockers"])
    def test_selection_chronology_and_identity(self):
        q=fixture();sel=selection(6,-1,5)
        with self.assertRaisesRegex(ValueError,"chronology"):review(**q,selections={"destination":sel})
        sel=selection(6,-1,6);sel["available_at"]=at(7)
        self.assertIn("destination_retrospective_selection_evidence",review(**q,selections={"destination":sel})["blockers"])
        sel["available_at"]=at(9)
        with self.assertRaisesRegex(ValueError,"Future"):review(**q,selections={"destination":sel})
        sel=selection(6,-1,6);sel["zone_id"]="unknown"
        with self.assertRaisesRegex(ValueError,"inventory"):review(**q,selections={"destination":sel})
    def test_cutoff_and_aggregation(self):
        q=fixture();q["tfs"]=(1,2,3,5)
        _,z=inventory(**q)
        self.assertTrue(all(datetime.fromisoformat(v["formed_at"])<=q["decision"] for v in z))
        q["bars"].append(dict(timestamp=at(8),open=1,high=999,low=1,close=999))
        self.assertEqual(inventory(**q)[1],z)
        q=fixture();q["bars"].pop(2)
        with self.assertRaisesRegex(ValueError,"Contiguous"):inventory(**q)
        q=fixture();q["decision"]+=timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"minute"):inventory(**q)
    def test_source_case_reproduction(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for sym,total in (("NQ",16),("MNQ",14)):
            full=r["symbols"][sym]["session_prefix"];morning=r["symbols"][sym]["morning_prefix"]
            self.assertEqual(full["total_unreached_ahead"],total)
            self.assertEqual(morning["total_unreached_ahead"],3)
            self.assertEqual(full["containing_upper_reference"],[{"tf":3,"direction":-1,"formed_ny":"2026-08-20 09:51","point_relation":"contains"}])
            self.assertEqual(morning["containing_upper_reference"],full["containing_upper_reference"])
        self.assertIsNone(r["source_destination_selected"])
        self.assertFalse(r["native_30s_data_verified"])
        self.assertFalse(r["execution_authorized"])

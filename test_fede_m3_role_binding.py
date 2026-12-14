"""Section 544: M3 role evidence across minute and half-minute cutoffs, synthetic."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import timedelta
from fede_m3_dossier420 import M3Store,replay,backup,restore,verify_archive
from fede_m3_sequence419 import decode_request,STEP
from fede_m3_economic421 import preview_role_selection
from fede_local_journal_store import digest,encode
from test_fede_2026_m3_destination_poi_review import fixture,T,at

def packet(v2):
    x=fixture();bars=x["bars"];bars[6]["low"]=101
    context=dict(opportunities=dict(M1=None,M2=None,M3=None),trade_taken=None,day_suitable=None,conditions={},coverage=None,same_clock_selection=None)
    selection=dict(liquidity_bar=at(6),width=1,reaction_id=f"1:{at(3).isoformat()}:1",
        destination_id=f"1:{at(6).isoformat()}:-1",trigger_formation=None)
    cut=at(8);tape=None
    if v2:
        rows=[]
        for b in bars:
            rows.append(dict(b))
            c=b["close"];rows.append(dict(timestamp=b["timestamp"]+STEP,open=c,high=c,low=c,close=c))
        rows.append(dict(timestamp=cut,open=105,high=108,low=104,close=108))
        selection["trigger_formation"]=at(5)+STEP
        tape=dict(feed_id="synthetic",provenance="synthetic_test",bars=rows)
        cut+=STEP
    q=dict(instrument="MNQ",feed_id="synthetic",review=encode(dict(bars=bars,cut=cut,side=1,selection=selection,context=context,tape=tape)))
    if v2:q["review_version"]=2
    r=replay(q)["sequence"]
    q["economic_plan"]=dict(known_at=cut.isoformat(),evidence_ref="synthetic",trigger="close" if v2 else "context_only",
        destination_id=selection["destination_id"],entry_reference="106",take_profit="107",
        stop_bar=at(7).isoformat(),stop_buffer_ticks=1,equity_usd="10000",risk_percent="0.5",contracts=1,
        entry_fee_per_contract="0.5",exit_fee_per_contract="0.5",entry_slippage_ticks=1,exit_slippage_ticks=1)
    if v2:q["economic_plan"]["stop_cadence_seconds"]=60
    def role(k,n):
        return dict(zone_id=selection[k+"_id"],selected_at=at(n).isoformat(),available_at=at(n).isoformat(),
            rationale="synthetic role",evidence_ref="synthetic")
    chosen=dict(reaction=role("reaction",3),destination=role("destination",6),
        liquidity=dict(reference_id=r["liquidity"]["1"]["reference_id"],timeframe=1,
            selected_at=at(8).isoformat(),evidence_ref="synthetic"))
    preview=preview_role_selection(decode_request(q["review"]),r,at(8),chosen)
    chosen["review_sha256"]=preview["review_sha256"]
    return q,chosen,preview

class M3RoleBindingTests(unittest.TestCase):
    def test_versions_and_trailing_half_separate(self):
        for v2 in (False,True):
            with self.subTest(v2=v2):
                q,chosen,preview=packet(v2);old=replay(q)
                q["economic_plan"]["poi_role_selection"]=chosen
                before=deepcopy(q);r=replay(q);self.assertEqual(q,before)
                e=r["economic"];self.assertEqual(e["poi_role_selection"],preview)
                self.assertEqual(r["sequence"],old["sequence"])
                self.assertEqual(e["risk"],old["economic"]["risk"])
                self.assertEqual(e["economic_sha256"],digest({k:v for k,v in e.items() if k!="economic_sha256"}))
                self.assertTrue(preview["role_review"]["roles"]["destination"]["zone"]["unreached_ahead"])
                self.assertEqual(preview["observation_at_decision"]["destination"]["unreached_ahead"],not v2)
                self.assertFalse(e["execution_authorized"])
                if v2:
                    self.assertIn("synthetic_data_only",e["blockers"])
                    self.assertEqual(r["sequence"]["trigger"]["close"],q["review"]["cut"])
                    self.assertIn("destination_not_unreached_ahead",e["blockers"])
                else:self.assertIn("native_30s_prefix_unavailable",e["blockers"])

    def test_bad_bindings_and_clocks(self):
        q,chosen,_=packet(True)
        for role,key,value in (("reaction","zone_id","foreign"),("destination","selected_at",at(5).isoformat()),
                ("destination","available_at",(at(8)+STEP).isoformat()),("liquidity","selected_at",at(7).isoformat()),
                ("liquidity","reference_id","foreign")):
            a=deepcopy(q);z=deepcopy(chosen);z[role][key]=value;a["economic_plan"]["poi_role_selection"]=z
            with self.subTest(role=role,key=key),self.assertRaises(ValueError):replay(a)
        q["economic_plan"]["poi_role_selection"]=dict(chosen,review_sha256="0"*64)
        with self.assertRaisesRegex(ValueError,"binding mismatch"):replay(q)

    def test_retrospective_role_blocker_propagated(self):
        q,chosen,_=packet(True)
        chosen["reaction"]["available_at"]=at(4).isoformat()
        seq=replay(q)["sequence"]
        chosen["review_sha256"]=preview_role_selection(decode_request(q["review"]),seq,at(8),
            {k:v for k,v in chosen.items() if k!="review_sha256"})["review_sha256"]
        q["economic_plan"]["poi_role_selection"]=chosen
        e=replay(q)["economic"]
        self.assertIn("poi_role_review:reaction_retrospective_selection_evidence",e["blockers"])
        self.assertFalse(e["comparison_ready"])

    def test_persistent_halfminute_review(self):
        q,chosen,_=packet(True);old={k:v for k,v in q.items() if k!="economic_plan"}
        q["economic_plan"]["poi_role_selection"]=chosen
        with TemporaryDirectory() as tmp:
            p=Path(tmp);db=p/"m3.db";arc=p/"m3.json"
            with M3Store(db,create=True) as s:
                a=s.save(dict(dossier_id="case",expected_head=None,request=old))
                b=s.save(dict(dossier_id="case",expected_head=a["row_hash"],request=q))
                z=deepcopy(q);changed=z["economic_plan"]["poi_role_selection"]
                changed["liquidity"]["evidence_ref"]="valid changed declaration"
                changed["review_sha256"]=preview_role_selection(decode_request(z["review"]),
                    b["result"]["sequence"],at(8),{k:v for k,v in changed.items() if k!="review_sha256"})["review_sha256"]
                self.assertNotEqual(replay(z)["economic"]["economic_sha256"],b["result"]["economic"]["economic_sha256"])
                with self.assertRaisesRegex(ValueError,"Economic plan"):
                    s.save(dict(dossier_id="case",expected_head=b["row_hash"],request=z))
            m=backup(db,arc);self.assertEqual(verify_archive(arc),m)
            restore(arc,p/"copy.db")
            with M3Store(p/"copy.db") as s:self.assertEqual(s.history(),[a,b])

if __name__=="__main__":
    unittest.main()

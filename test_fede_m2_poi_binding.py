"""Section 543: M2 causal POI selection with real sequence and store; synthetic data."""
import unittest
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_m2_dossier417 import M2Store,replay,backup,restore,verify_archive
from fede_m2_sequence416 import decode_request
from fede_structure_liquidity_poi_tool import inventory,compare_at
from fede_local_journal_store import digest,encode

T=datetime(2026,10,1,13,30,tzinfo=timezone.utc)
M=timedelta(minutes=1)

def packet():
    prices=[(100,105,99,102)]*5+[(102,125,100,120),(120,140,119,125),
        (125,128,115,120),(120,125,114,118),(118,122,110,115)]+[(115,120,110,116)]*5+[
        (116,121,112,119),(119,130,118,125),(125,126,115,120),
        (120,122,114,118),(118,120,113,117),(117,118,115,116),
        (113,114,112,113),(108,109,106,108),(108,112,107,110),(111,118,111,117)]
    bars=[dict(timestamp=T+i*M,open=o,high=h,low=l,close=c) for i,(o,h,l,c) in enumerate(prices)]
    selection=dict(expansion_start=T+10*M,expansion_end=T+16*M,poi_bar=T+10*M,
        trigger_bar=T+22*M,final_bar=T+5*M,intermediate_bar=T+16*M,pivot_width=1)
    context=dict(opportunities=dict(M1=None,M2=None,M3=None),trade_taken=None,
        day_suitable=None,conditions={},coverage=None,same_clock_selection=None)
    q=dict(instrument="MNQ",feed_id="synthetic",review=encode(dict(bars=bars,cut=T+25*M,
        side=1,selection=selection,context=context)))
    r=replay(q)["sequence"]
    q["economic_plan"]=dict(known_at=q["review"]["cut"],evidence_ref="synthetic",
        trigger="close",final_reference_id=r["objectives"]["final_reference_id"],
        intermediate_reference_id=r["objectives"]["intermediate_reference_id"],
        target_offset_ticks=0,entry_reference="117",stop_bar=(T+24*M).isoformat(),stop_buffer_ticks=1,
        equity_usd="10000",risk_percent="0.5",contracts=1,entry_fee_per_contract="0.5",
        exit_fee_per_contract="0.5",entry_slippage_ticks=1,exit_slippage_ticks=1)
    inv=inventory(bars=bars,cut=T+25*M,timeframes=(1,5),widths=(1,))
    ids=dict(liquidity_id=r["objectives"]["final_reference_id"],poi_id=r["poi_reference_id"])
    comparison=compare_at(output=inv,bars=bars,selection_at=T+15*M,**ids)
    chosen=dict(**ids,selection_at=(T+15*M).isoformat(),review_sha256=comparison["review_sha256"],
        evidence_ref="synthetic pair")
    return q,chosen,comparison

class M2POIBindingTests(unittest.TestCase):
    def test_exact_selection_and_legacy_economics(self):
        q,chosen,comparison=packet()
        base=replay(q)
        q["economic_plan"]["liquidity_poi_selection"]=chosen
        before=deepcopy(q);r=replay(q)
        self.assertEqual(q,before)
        self.assertEqual(r["sequence"],base["sequence"])
        e=r["economic"];old=base["economic"]
        self.assertEqual(e["liquidity_poi_selection"]["review"],comparison)
        self.assertEqual(e["risk"],old["risk"])
        self.assertEqual(e["objectives"],old["objectives"])
        self.assertEqual(e["economic_sha256"],digest({k:v for k,v in e.items() if k!="economic_sha256"}))
        self.assertNotEqual(e["economic_sha256"],old["economic_sha256"])
        self.assertFalse(e["liquidity_poi_selection"]["source_selection_confirmed"])
        self.assertFalse(e["execution_authorized"])

    def test_reject_wrong_poi_hash_and_cut(self):
        q,chosen,_=packet()
        for k,v in (("poi_id","foreign"),("review_sha256","0"*64),
                    ("selection_at",(T+14*M).isoformat()),("selection_at",(T+26*M).isoformat()),
                    ("evidence_ref","")):
            a=deepcopy(q);a["economic_plan"]["liquidity_poi_selection"]=dict(chosen,**{k:v})
            with self.subTest(k=k,v=v),self.assertRaises(ValueError):replay(a)

    def test_immutable_selection_and_backup_restore(self):
        q,chosen,_=packet()
        legacy={k:v for k,v in q.items() if k!="economic_plan"}
        q["economic_plan"]["liquidity_poi_selection"]=chosen
        with TemporaryDirectory() as tmp:
            p=Path(tmp);db=p/"m2.db";arc=p/"m2.json"
            with M2Store(db,create=True) as s:
                a=s.save(dict(dossier_id="synthetic",expected_head=None,request=legacy))
                b=s.save(dict(dossier_id="synthetic",expected_head=a["row_hash"],request=q))
                self.assertEqual(s.history(),[a,b])
                changed=deepcopy(q);changed["economic_plan"]["liquidity_poi_selection"]["evidence_ref"]="changed"
                with self.assertRaisesRegex(ValueError,"Economic plan"):
                    s.save(dict(dossier_id="synthetic",expected_head=b["row_hash"],request=changed))
            m=backup(db,arc);self.assertEqual(verify_archive(arc),m)
            restore(arc,p/"restored.db")
            with M2Store(p/"restored.db") as s:self.assertEqual(s.history(),[a,b])

if __name__=="__main__":
    unittest.main()

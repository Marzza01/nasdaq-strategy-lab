"""Bounded archive coverage sensitivity, publish counts not source prices."""
from datetime import datetime,timedelta
from collections import Counter
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous
from fede_2026_source_schedule import NY
from fede_2026_model_review_contract import htf_history_plan
from fede_2026_m1_period_liquidity import inventory

PUBLIC=ROOT/"reports/fede_2026_m1_period_coverage_section293_2026-12-10.json"
MIN=timedelta(minutes=1)
def build():
    parent=ROOT/"reports/fede_2026_m1_two_case_sequence_section288_2026-12-10.json"
    hashes=json.loads(parent.read_text(encoding="utf-8"))["input_hashes"]
    records=[]
    for symbol in ("NQ","MNQ"):
        path=DATA.with_name(symbol+"_1m_sample.csv")
        if sha256(path.read_bytes()).hexdigest()!=hashes[symbol]:raise ValueError("Archive identity changed")
        data=load(path)
        for day,minute in (("2026-08-17",33),("2026-08-20",41),("2026-09-16",31)):
            origin=datetime.fromisoformat(day+"T07:30:00").replace(tzinfo=NY)
            cut=origin+timedelta(hours=1,minutes=30+minute)
            for days in (5,10,20):
                ranges=htf_history_plan(origin,days)["ranges"]
                ranges=ranges[:-1]+[(ranges[-1][0],cut)]
                parts=[contiguous(data,a,(b-a)//MIN) for a,b in ranges]
                if any(p is None for p in parts):
                    records.append(dict(symbol=symbol,day=day,days=days,status="archive_incomplete"));continue
                r=inventory(parts,origin=origin,cut=cut,days=days)
                refs=r["references"]
                records.append(dict(symbol=symbol,day=day,days=days,status="nominal_archive_geometry",
                    completed_sessions=r["completed_daily_sessions"],eligible_triplets=r["eligible_daily_triplets"],
                    kinds=dict(Counter(x["kind"] for x in refs)),
                    daily_fvg_position_counts=dict(Counter(x["position_vs_completed_close"] for x in refs if x["kind"]=="daily_fvg")),
                    roll_flagged_references=sum(x["policy_roll_between_reference_and_decision"] for x in refs),
                    exclusions=r["exclusions"]))
    return dict(input_hashes=hashes,parent_sha256=sha256(parent.read_bytes()).hexdigest(),
        records=records,source_2025_definition_only=True,raw_prices_published=False,
        archive_contract_authenticated=False,source_selection_confirmed=False,execution_authorized=False)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    for x in r["records"]:print(x["symbol"],x["day"],x["days"],x.get("completed_sessions"),x.get("eligible_triplets"),x.get("kinds"),x.get("daily_fvg_position_counts"))

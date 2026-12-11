"""Isolated HTF path-count benchmark, not a full capture timing test."""
from datetime import datetime,timedelta
from pathlib import Path
from time import perf_counter
from unittest.mock import patch
import json
from fede_2026_asia_pm_candidates import DATA,load,contiguous
from fede_2026_model_review_contract import htf_history_ranges
from fede_2026_m1_htf_objectives import inventory,project,trigger_snapshot,_path_counter
from fede_2026_bound_context_review import digest
from fede_2026_source_schedule import NY

PUBLIC=Path(__file__).resolve().parent/"reports/fede_m1_htf_path_count_section307_2026-12-11.json"

def linear(zones,side):
    def count(price):
        path=[z for z in zones if (z["lower"]<price if side==1 else z["upper"]>price)]
        return len(path),sum(z["uncontacted_in_observed_minutes"] for z in path)
    return count

def build():
    origin=datetime(2026,9,16,7,30,tzinfo=NY)
    cut=datetime(2026,9,16,9,31,tzinfo=NY)
    earlier=cut-timedelta(minutes=2)
    data=load(DATA);rows=[]
    for days in (5,20):
        ranges=htf_history_ranges(origin,days)
        parts=[]
        for a,b in ranges[:-1]+[(ranges[-1][0],cut)]:
            part=contiguous(data,a,(b-a)//timedelta(minutes=1))
            if part is None:raise ValueError("Incomplete archive")
            parts.append(part)
        inv=inventory(parts,cut,("session18","civil00"),include_all=True)
        chrono=dict(first_wick_observed_at=earlier.isoformat(),first_strict_close_observed_at=cut.isoformat())
        known=origin.isoformat()
        for side in (-1,1):
            def run():
                return [project(inv,side,known,chrono),
                    *[trigger_snapshot(inv,side,known,trigger=t,completed_close=next(b["close"] for b in parts[-1] if b["timestamp"]==t-timedelta(minutes=1))) for t in (earlier,cut)]]
            with patch("fede_2026_m1_htf_objectives._path_counter",linear):
                start=perf_counter();baseline=run();old=perf_counter()-start
            start=perf_counter();optimized=run();new=perf_counter()-start
            if baseline!=optimized or digest(baseline)!=digest(optimized):raise ValueError("Projection changed")
            rows.append(dict(nominal_days=days,side=side,point_associations=[r["point_count"] for r in optimized],
                zone_associations=[len(r["forward_zone_references"]) for r in optimized],
                linear_seconds=round(old,6),indexed_seconds=round(new,6),projection_sha256=digest(optimized),exact_match=True))
            print("PATH COUNT "+str(days)+" days side "+str(side),flush=True)
    return dict(scope="three HTF projections per sample, inventory creation excluded",
        day="2026-09-16",measurements=rows,source_adjudicated=False,
        full_capture_speedup_certified=False,execution_authorized=False,raw_prices_published=False)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))

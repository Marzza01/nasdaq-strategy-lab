"""Cross-case stop/management boundary; documentary comparison, not a new policy."""
import json
from fractions import Fraction
from hashlib import sha256
from fede_2026_asia_pm_candidates import ROOT
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_m1_offline_bracket import SPEC,BE_SPEC,PARTIAL_SPEC,V2_MODES
from fede_m1_path_discrimination403 import PUBLIC as PATH_REPORT

PUBLIC=ROOT/"reports/fede_m1_bracket_source_boundary_section404_2026-12-12.json"
REPORTS={
    "aug17":("fede_2026_m1_stop_source_section280_2026-12-10.json","46bec2ec73ece583e58d25d3263d465a73fd6206a208361977cb55b89644bf5b"),
    "aug20":("fede_2026_m1_aug20_causal_bracket_section287_2026-12-10.json","32698c3fef376815fe52cb62abf3a4c79581d3663907696dc8c11300004ad02f")}
PATH_SHA="5d4ec4cf69d0badae5794b778b4dbabf3ed082520d37730f366223b1397e11ff"
CAPTION_SHA="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e"
# Matching the conditional candidate identities from section403, not selecting source trades.
ANCHORS={
    "invalidation_bar_high":("high_09:32","high_09:40"),
    "opening_to_cut_high":("opening_to_cut_high","opening_to_cut_high"),
    "conditional_ifvg_triplet_high":("ifvg_931_triplet_high","gap_936_triplet_high"),
    "conditional_ifvg_upper":("ifvg_931_upper","gap_936_upper")}
TOLERANCES=(1,2,4,8) # additional engineering allowance in ticks beyond leave-one-out envelope

def span(row):
    if "leave_one_out_min" in row:lo,hi=row["leave_one_out_min"],row["leave_one_out_max"]
    else:lo,hi=row["loo_min"],row["loo_max"]
    lo,hi=Fraction(str(lo))*4,Fraction(str(hi))*4
    if lo>hi:raise ValueError("Invalid sensitivity envelope")
    return lo,hi

def buffers(row,tolerance):
    if type(tolerance) is not int or tolerance<0:raise ValueError("Nonnegative integer tolerance required")
    lo,hi=span(row);lo-=tolerance;hi+=tolerance
    first=max(0,-(-lo.numerator//lo.denominator));last=hi.numerator//hi.denominator
    return list(range(first,last+1))

def compare(a,b):
    result={}
    for label,(ka,kb) in ANCHORS.items():
        observations=[]
        for sym in ("NQ","MNQ"):
            for day,report,key in ((17,a,ka),(20,b,kb)):
                v=report["symbols"][sym]
                if day==20:v=v["samples"]["995"]
                row=v["stop_offsets"][key];lo,hi=span(row)
                observations.append(dict(symbol=sym,day=day,reference=key,
                    offset_points=row["offset_points"],loo_ticks=[float(lo),float(hi)],
                    compatible_nonnegative_buffers={str(t):buffers(row,t) for t in TOLERANCES}))
        common={}
        for t in TOLERANCES:
            values=[set(x["compatible_nonnegative_buffers"][str(t)]) for x in observations]
            common[str(t)]=sorted(set.intersection(*values))
        result[label]=dict(observations=observations,common_buffer_ticks=common,
            frozen_one_tick_compatible_all_at_4tick_allowance=1 in common["4"])
    return result

def source_management(track):
    checks=[(1070,1120,("primer m","no es mi tp","muchas de las veces","mover el stop loss")),
            (1200,1240,("0.5","0.7%","un trade al","un trade por sesi"))]
    for a,b,terms in checks:
        if not all(t in window(track,a,b) for t in terms):raise ValueError("Missing management source anchor")
    return dict(risk_percent_range=["0.5","0.7"],frequency_modes=["one_per_day","one_per_session_if_both_sessions_traded"],
        end_after_tp_or_sl=True,be_reference_concept="first_intermediate_high_or_low_distinct_from_final_target",
        be_scope="general_practice_explained_during_M2_example",be_mandatory=False,
        source_exact_be_price=None,source_be_cost_offset=None,source_be_activation_delay=None,
        source_partial_quantity=None,source_reentry_after_be=None,source_m1_stop_buffer=None,
        source_fixed_rr=None,source_minimum_rr=None,source_automatic_position_sizing=None)

def build():
    r={}
    for key,(name,h) in REPORTS.items():
        data=json.loads((ROOT/"reports"/name).read_text(encoding="utf-8"))
        if digest(data)!=h:raise ValueError("Frozen report mismatch")
        r[key]=data
    path=json.loads(PATH_REPORT.read_text(encoding="utf-8"))
    if digest(path)!=PATH_SHA or path["source_rule_certified"]:raise ValueError("Path report mismatch")
    for sym in ("NQ","MNQ"):
        for day,minute in (("17","09:31"),("20","09:36")):
            if not all(len(v)==1 and v[0][11:16]==minute for v in path["consistent_member_identities"][sym][day].values()):
                raise ValueError("Conditional path identity mismatch")
    raw=(ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt").read_bytes()
    if sha256(raw).hexdigest()!=CAPTION_SHA:raise ValueError("Caption identity mismatch")
    management=source_management(cues(raw))
    drawings=[dict(day=17,stop_ticks=101,target_ticks=194,ratio_exact=str(Fraction(194,101)),scope="earlier_drawing"),
        dict(day=17,stop_ticks=101,target_ticks=137,ratio_exact=str(Fraction(137,101)),scope="later_drawing"),
        dict(day=20,stop_ticks=255,target_ticks=324,ratio_exact=str(Fraction(324,255)),scope="frame_980"),
        dict(day=20,stop_ticks=255,target_ticks=323,ratio_exact=str(Fraction(323,255)),scope="frame_995")]
    return dict(section=404,source_video_id="IzV6U0RjU7k",parent_sha256=PATH_SHA,caption_sha256=CAPTION_SHA,
        input_reports=REPORTS,anchor_comparisons=compare(r["aug17"],r["aug20"]),drawings=drawings,management=management,
        frozen_engineering=dict(stop=SPEC["stop"],buffer_ticks=SPEC["buffer_ticks"],be_activation=BE_SPEC["activation"],
            be_stop=BE_SPEC["stop"],partial_quantity=PARTIAL_SPEC["quantity"],v2_modes=V2_MODES),
        scope="reused calibrated visual reports; two retrospective examples and correlated feeds; no fresh frame measurement",
        tolerance_ticks=list(TOLERANCES),loo_is_not_confidence_interval=True,source_anchor_selected=None,
        source_buffer_selected=None,source_rule_certified=False,execution_authorized=False,official_results_changed=False)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("COMMON",{k:v["common_buffer_ticks"] for k,v in r["anchor_comparisons"].items()})
    print("SHA",digest(r))

"""Manually read source drawing labels, with exact arithmetic; not actual fills."""
from fractions import Fraction
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT
from fede_2026_source_example_path_crosscheck import FRAMES

PUBLIC=ROOT/"reports/fede_2026_m1_bracket_visual_section281_2026-12-10.json"
# Four inspected frames of the SAME edited TradingView short-position drawing.
# Distances in quarter-point ticks, displayed ratio as decimal text.
READINGS=(
    (1180,178,117,"0.66","below_horizontal_low"),
    (1181,135,160,"1.19","below_horizontal_low"),
    (1182,101,194,"1.92","below_horizontal_low"),
    (1188,101,137,"1.36","above_horizontal_low"),
)
def compare(rows):
    out=[]
    for offset,stop,target,label,location in rows:
        if type(offset) is not int or type(stop) is not int or type(target) is not int or min(stop,target)<=0:
            raise ValueError("Invalid measured drawing")
        if out and offset<=out[-1]["offset_seconds"]:raise ValueError("Nonmonotonic frame sequence")
        ratio=Fraction(target,stop)
        if abs(ratio-Fraction(label))>Fraction(1,200):raise ValueError("Inconsistent ratio label")
        if location not in ("above_horizontal_low","below_horizontal_low"):raise ValueError("Unknown relative location")
        prev=out[-1] if out else None
        out.append(dict(offset_seconds=offset,stop_ticks=stop,target_ticks=target,
            stop_points=str(Fraction(stop,4)),target_points=str(Fraction(target,4)),
            displayed_ratio=label,exact_gross_ratio=str(ratio),
            target_relative_to_horizontal_low=location,
            stop_distance_delta_ticks=None if prev is None else stop-prev["stop_ticks"],
            target_distance_delta_ticks=None if prev is None else target-prev["target_ticks"]))
    return out

def build():
    rows=compare(READINGS)
    return dict(source_id="IzV6U0RjU7k",case_date="2026-08-17",
        frame_hashes={str(n):sha256((FRAMES/f"full_{n}.jpg").read_bytes()).hexdigest() for n,*_ in READINGS},
        prior_audit_sha256=sha256((ROOT/"reports/fede_2026_m1_stop_source_section280_2026-12-10.json").read_bytes()).hexdigest(),
        transcript_sha256=sha256((ROOT/"FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md").read_bytes()).hexdigest(),
        frames=rows,narrated_ratio="1.3",last_displayed_ratio="1.36",
        last_ratio_difference_exact=str(Fraction(137,101)-Fraction(13,10)),
        same_drawing_observations_not_independent_trades=True,
        intermediate_frames_missing=True,absolute_entry_stop_target_certified=False,
        source_fixed_stop_ticks=None,source_fixed_ratio=None,source_target_equals_horizontal_low=None,
        final_frame_is_last_inspected_not_final_order=True,
        real_fill_verified=False,source_rule_promoted=False,execution_authorized=False,trade_signal=False)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))

"""Shared completed-bar reference geometry, without source selection.
Indices are exclusive bar ends relative to caller's validated minute prefix.
Thresholds need not imply traded contact. Sweep/reclaim policy stays separate.
"""
from math import isfinite

def scan_reference(rows, *, start, lower, upper, direction, native_tf=1):
    if type(direction) is not int or direction not in (-1,1):
        raise ValueError("Explicit direction required")
    if type(start) is not int or not 0<=start<=len(rows) or type(native_tf) is not int or native_tf<1:
        raise ValueError("Invalid reference clock")
    if not all(isfinite(x) for x in (lower,upper)) or lower>upper:
        raise ValueError("Invalid bounds")
    near,far=(lower,upper) if direction==1 else (upper,lower)
    overlap=near_hit=far_hit=wick=close=native_close=post_native_overlap=None
    field="high" if direction==1 else "low"
    for i in range(start,len(rows)):
        b=rows[i];end=i+1
        extreme=b[field]
        contact=b["low"]<=upper and b["high"]>=lower
        if contact:
            if overlap is None:overlap=end
            if native_close is not None and post_native_overlap is None:post_native_overlap=end
        if near_hit is None and direction*(extreme-near)>=0:near_hit=end
        if far_hit is None and direction*(extreme-far)>=0:far_hit=end
        if wick is None and direction*(extreme-far)>0:wick=end
        if direction*(b["close"]-far)>0:
            if close is None:close=end
            if native_close is None and end%native_tf==0:native_close=end
        if overlap and near_hit and far_hit and wick and close and native_close and post_native_overlap:break
    return dict(overlap=overlap,near=near_hit,far=far_hit,wick=wick,close=close,
                native_close=native_close,post_native_overlap=post_native_overlap)

"""Optional immutable declared traded volume for fixed M2/M3 snapshots.

A checksum proves binding to supplied prices, not market or receipt authenticity.
Legacy price-only requests remain valid, and no missing volume is imputed.
"""
from fede_august_session_market_consistency import normalize,stamp,MIN,HALF
from fede_local_journal_store import digest
from fede_2026_opportunity_ledger_review import ident

FORMAT="fede_dossier_volume_evidence/v1"
MAX=2**63-1

def price_prefixes(request):
    raw=request["review"];cut=stamp(raw["cut"])
    basecut=cut-HALF if cut.second==30 else cut
    prices={"60":normalize(raw["bars"],basecut,MIN)}
    if raw.get("tape") is not None:
        prices["30"]=normalize(raw["tape"]["bars"],cut,HALF)
    return prices

def hash_prices(prices):
    return digest([[t,list(prices[t])] for t in sorted(prices)])

def hash_volume(values):
    return digest([[t,values[t]] for t in sorted(values)])

def volume(v):
    if type(v) is not int or not 0<=v<=MAX:
        raise ValueError("Exact nonnegative integer traded volume required")
    return v

def minute_volume(half):
    items=sorted(half.items())
    out={}
    for i in range(0,len(items)-1,2):
        a,x=items[i];b,y=items[i+1]
        if stamp(a).second or stamp(b)!=stamp(a)+HALF:
            raise ValueError("Invalid half-minute volume alignment")
        out[a]=volume(x+y)
    return out

def validate(request,packet):
    expected={"format","instrument","feed_id","provenance","evidence_ref","cadences"}
    if not isinstance(packet,dict) or set(packet)!=expected or packet["format"]!=FORMAT:
        raise ValueError("Exact volume evidence packet required")
    if any(packet[k]!=request[k] for k in ("instrument","feed_id")):
        raise ValueError("Volume market identity mismatch")
    if packet["provenance"] not in ("synthetic_test","declared_observed_traded_volume"):
        raise ValueError("Explicit traded volume provenance required")
    ident(packet["evidence_ref"])
    prices=price_prefixes(request);cad=packet["cadences"]
    if not isinstance(cad,dict) or not {"60"}<=set(cad)<=set(prices):
        raise ValueError("Volume evidence requires complete minute coverage and existing cadences")
    values={}
    for k,item in cad.items():
        if not isinstance(item,dict) or set(item)!={"ohlc_sha256","rows"} or item["ohlc_sha256"]!=hash_prices(prices[k]):
            raise ValueError("Volume price prefix binding mismatch")
        rows=item["rows"]
        if not isinstance(rows,list) or len(rows)!=len(prices[k]):
            raise ValueError("Volume coverage mismatch")
        v={}
        for t,r in zip(sorted(prices[k]),rows):
            if not isinstance(r,dict) or set(r)!={"timestamp","volume"} or stamp(r["timestamp"]).isoformat()!=t:
                raise ValueError("Volume timestamp mismatch")
            v[t]=volume(r["volume"])
        values[k]=v
    if "30" in values and minute_volume(values["30"])!=values["60"]:
        raise ValueError("Half-minute volume does not reconcile to complete minutes")
    summary=dict(format="fede_dossier_volume_review/v1",evidence_sha256=digest(packet),
        provenance=packet["provenance"],evidence_ref=packet["evidence_ref"],
        cadences={k:dict(bars=len(v),volume_sha256=hash_volume(v),
            ohlc_sha256=cad[k]["ohlc_sha256"]) for k,v in values.items()},
        minute_volume_reconciled="30" in values,provider_authenticated=False,
        receipt_authenticated=False,execution_authorized=False)
    return values,dict(summary,review_sha256=digest(summary))

def build(request,*,volumes,provenance,evidence_ref):
    prices=price_prefixes(request)
    if not isinstance(volumes,dict) or not set(volumes)<=set(prices):
        raise ValueError("Unknown volume cadence")
    packet=dict(format=FORMAT,instrument=request["instrument"],feed_id=request["feed_id"],
        provenance=provenance,evidence_ref=evidence_ref,
        cadences={k:dict(ohlc_sha256=hash_prices(prices[k]),rows=[
            dict(timestamp=stamp(t).isoformat(),volume=volume(v)) for t,v in rows])
            for k,rows in volumes.items()})
    validate(request,packet)
    return packet

def replay_with_volume(request,replay):
    if not isinstance(request,dict) or "volume_evidence" not in request:return replay(request)
    raw={k:v for k,v in request.items() if k!="volume_evidence"}
    result=replay(raw)
    _,summary=validate(raw,request["volume_evidence"])
    return dict(result,volume_review=summary)

def check_revision(old,new):
    if "volume_evidence" in old and old["volume_evidence"]!=new.get("volume_evidence"):
        raise ValueError("Volume evidence changed; use new dossier")

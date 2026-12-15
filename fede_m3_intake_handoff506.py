"""Section 506: audited M3 data handoff, private tape only, no auto-selection."""
from pathlib import Path
from datetime import datetime
import json
import pandas as pd
from fede_2026_m3_subminute_intake import (ROOT,DATA,START,CUT,END,SYMBOLS,COLS,hash_file,read_normalized,aggregate,audit_csv)
from fede_m3_sparse_intake import audit as sparse_audit
from fede_nt_historical_tick_intake474 import audit as tick_audit,parse,buckets
from fede_kibot_tick_intake601 import normalized_delivery,audit_result
from fede_m3_sequence419 import half_clock,decode_request
from fede_m3_dossier420 import replay
from fede_local_journal_store import canonical,digest
from fede_local_journal_backup import write_new
OUT=ROOT/'reports/fede_m3_intake_handoff_section506_2026-12-13.json'

def prepare(path,manifest,baseline=None,*,include_volume=False,include_contract=False):
    """No network. Both source and baseline bytes pinned through parsing."""
    if set(manifest)!={'route','permission_ref','provenance','delivery'}:raise ValueError('Exact handoff manifest required')
    if manifest['provenance'] not in ('synthetic_test','declared_observed_30s'):raise ValueError('Explicit provenance required')
    if not isinstance(manifest['permission_ref'],str) or not manifest['permission_ref'].strip():raise ValueError('Declared permission required')
    d=manifest['delivery'];route=manifest['route'];symbol=d['symbol']
    if route=='kibot_ticks' and symbol=='NQU26':symbol='NQU6'
    if symbol not in SYMBOLS:raise ValueError('Dated contract required')
    base=Path(baseline) if baseline is not None else DATA.with_name(SYMBOLS[symbol]+'_1m_sample.csv')
    h,bh=hash_file(path),hash_file(base)
    if route=='dense_csv':
        if set(d)!={'symbol','seconds','provider','delivery_ref','input_sha256'} or d['input_sha256']!=h:raise ValueError('Exact dense delivery identity required')
        a=audit_csv(path=path,symbol=symbol,seconds=d['seconds'],provider=d['provider'],delivery_ref=d['delivery_ref'],baseline=base)
        ok=a['strict_prefix_geometry_available']
        f=aggregate(read_normalized(path,symbol,d['seconds']),d['seconds'],30)
    elif route=='sparse_1s':
        a=sparse_audit(path=path,manifest=d,baseline=base)
        ok=a['sparse_prefix_candidate_for_manual_geometry_review']
        f=aggregate(read_normalized(path,symbol,1),1,30)
    elif route=='nt_last_ticks':
        if d.get('permission_ref')!=manifest['permission_ref']:raise ValueError('Permission declaration mismatch')
        a=tick_audit(path,d,base);ok=a['geometry_prefix_available']
        x=parse(path,d['format']);f=buckets(x[(x.index>=START)&(x.index<END)],30)
    elif route=='kibot_ticks':
        if d.get('permission_ref')!=manifest['permission_ref']:raise ValueError('Permission declaration mismatch')
        with normalized_delivery(path,d) as (normalized,converted,original):
            a=audit_result(tick_audit(normalized,converted,base),d,original,converted['input_sha256'])
            ok=a['geometry_prefix_available']
            x=parse(normalized,converted['format']);f=buckets(x[(x.index>=START)&(x.index<END)],30)
    else:raise ValueError('Unsupported intake route')
    audited_original=a['original_input_sha256'] if route=='kibot_ticks' else a['input_sha256']
    if hash_file(path)!=h or hash_file(base)!=bh or audited_original!=h or a['baseline_sha256']!=bh:raise ValueError('Input changed during handoff')
    if not ok:raise ValueError('Incomplete or unreconciled prefix: no tape emitted')
    want=pd.date_range(START,CUT,freq='30s',inclusive='left')
    prefix=f.loc[(f.index>=START)&(f.index<CUT)]
    if not prefix.index.equals(want):raise ValueError('Exact 230 half-minute timestamps required')
    # All prices originate from admitted positive-volume observations, never split minutes.
    rows=[dict(timestamp=t.isoformat(),**{k:int(v[k])/4 for k in COLS[:4]}) for t,v in prefix.iterrows()]
    minute=[]
    for i in range(0,len(rows),2):
        x,y=rows[i:i+2]
        minute.append(dict(timestamp=x['timestamp'],open=x['open'],high=max(x['high'],y['high']),low=min(x['low'],y['low']),close=y['close']))
    feed_id='intake:'+digest(dict(route=route,delivery=d,input_sha256=h,baseline_sha256=bh))
    result=dict(format='fede_m3_intake_handoff/v1',instrument=SYMBOLS[symbol],raw_contract=symbol,
        manifest=manifest,baseline_override=baseline is not None,cut=CUT.isoformat(),input_sha256=h,baseline_sha256=bh,audit=a,
        minute_context=minute,tape=dict(feed_id=feed_id,provenance=manifest['provenance'],bars=rows),
        prefix_volume_reconciled=True,permission_authenticated=False,provider_authenticated=False,
        source_contract_authenticated=False,source_trigger_selected=None,execution_authorized=False)
    if include_volume:
        from fede_dossier_volume_evidence import build,minute_volume
        counts={t.isoformat():int(v) for t,v in prefix["volume"].items()}
        request=dict(instrument=result["instrument"],feed_id=feed_id,
            review=dict(bars=minute,cut=result["cut"],tape=result["tape"]))
        result["volume_evidence"]=build(request,volumes={"60":list(minute_volume(counts).items()),"30":list(counts.items())},
            provenance="synthetic_test" if manifest["provenance"]=="synthetic_test" else "declared_observed_traded_volume",
            evidence_ref="audited_intake:"+digest(dict(input_sha256=h,baseline_sha256=bh,delivery=d)))
    if include_contract:
        from fede_dossier_contract_evidence import build
        # Explicit mapping limited to the fixed August 2026 intake inventory.
        dated={"NQU6":"NQU2026","MNQU6":"MNQU2026"}[symbol]
        request=dict(instrument=result["instrument"],feed_id=feed_id,
            review=dict(bars=minute,cut=result["cut"],tape=result["tape"]))
        result["contract_evidence"]=build(request,contract=dated,
            provenance="synthetic_test" if manifest["provenance"]=="synthetic_test" else "declared_audited_intake",
            evidence_ref="audited_intake:"+digest(dict(input_sha256=h,baseline_sha256=bh,delivery=d)))
    return dict(result,handoff_sha256=digest(result))

def attach(path,manifest,request,formation,baseline=None,*,include_volume=False,include_contract=False):
    """Reaudit source, require explicit gap selection and exact existing minute context."""
    h=prepare(path,manifest,baseline,include_volume=include_volume,include_contract=include_contract)
    if set(request)!={'instrument','feed_id','review'} or request['instrument']!=h['instrument']:raise ValueError('Exact M3 template identity required')
    q=decode_request(request['review'])
    if q['tape'] is not None or q['selection']['trigger_formation'] is not None:raise ValueError('Unbound template required')
    if q['cut']!=CUT.to_pydatetime():raise ValueError('Exact August context cutoff required')
    from fede_day17_19_execution_review import ticks
    from fede_structure_liquidity_poi_tool import clock
    def key(b):
        t=b['timestamp'];t=datetime.fromisoformat(t) if isinstance(t,str) else t
        return (clock(t).isoformat(),*(ticks(b[k]) for k in COLS[:4]))
    if [key(b) for b in q['bars']]!=[key(b) for b in h['minute_context']]:raise ValueError('Template minute context mismatch')
    from copy import deepcopy
    r=deepcopy(request);r['feed_id']=h['tape']['feed_id'];r['review']['tape']=h['tape']
    r['review']['selection']['trigger_formation']=half_clock(formation).isoformat()
    if include_volume:r["volume_evidence"]=h["volume_evidence"]
    if include_contract:r["contract_evidence"]=h["contract_evidence"]
    out=replay(r)
    if out['sequence']['trigger']['provenance']!=manifest['provenance']:raise ValueError('Provenance mismatch')
    return dict(request=r,handoff_sha256=h['handoff_sha256'],review=out,source_model_certified=False,execution_authorized=False)

def export(path,manifest,dest,baseline=None,*,include_volume=False,include_contract=False):
    h=prepare(path,manifest,baseline,include_volume=include_volume,include_contract=include_contract)
    write_new(dest,canonical(h).encode('utf-8'));return h

def main():
    import argparse
    from fede_october_dossier413 import read_json
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',required=True);p.add_argument('--manifest',required=True)
    p.add_argument('--baseline');p.add_argument('--output',required=True)
    p.add_argument('--template');p.add_argument('--formation');p.add_argument('--with-volume',action='store_true');p.add_argument('--with-contract',action='store_true')
    a=p.parse_args()
    if bool(a.template)!=bool(a.formation):p.error('Template and explicit formation required together')
    m=read_json(a.manifest)
    if a.template:
        r=attach(a.input,m,read_json(a.template),a.formation,a.baseline,include_volume=a.with_volume,include_contract=a.with_contract)
        write_new(a.output,canonical(r).encode('utf-8'))
    else:
        r=export(a.input,m,a.output,a.baseline,include_volume=a.with_volume,include_contract=a.with_contract)
    print(r['handoff_sha256'],flush=True)
if __name__=='__main__':main()

"""Same-tape structural and delivery-level comparison; no automatic source labels."""
from pathlib import Path
from hashlib import sha256
from datetime import timedelta
from fede_october_bound_management412 import geometry,view
from fede_2026_october_profile import clock
from fede_cisd_scope424 import compare as cisd
from fede_october_reference_freshness456 import inspect
from fede_ifvg_version_scope import cues,window
from fede_2026_october_source_review409 import norm
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_structure_delivery_comparison_section457_2026-12-12.json"
CAP=ROOT/"reports/_source_caption_temp"
FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
TRACKS=[
 ("SuJNZM2pzmI.es.vtt","afcc42c3fe7d596fed0b588faa6a1c1287b87234df87d9ab4206d3c5ef92c188",220,275,("no es un bos","cierra por","desplazarse","falso quiebre")),
 ("SuJNZM2pzmI.es.vtt","afcc42c3fe7d596fed0b588faa6a1c1287b87234df87d9ab4206d3c5ef92c188",985,1070,("market structure shift","ultimo minimo","estructura interna","desplazamiento")),
 ("l568b_-taTY.es.vtt","0d1b233d56cb7f032dd11e59176f2f4f28d9ca9fec425649129f576814e545cb",931,998,("smt a favor de la tendencia","quiebre de estructura a la baja","maximo protegido")),
 ("section409/f95Gt3-iIvo.es-orig.vtt","01e1286eca07f7b53c737837e0cd682ca62b06795ad68cca7bde55eb86c14a2c",543,568,("agregar mas contratos","cerrar por encima","change state of delivery","30 segundos"))]
def documentary():
    refs=[]
    for n,h,a,b,terms in TRACKS:
        raw=(CAP/n).read_bytes()
        if sha256(raw).hexdigest()!=h or not all(t in norm(window(cues(raw),a,b)) for t in terms):
            raise ValueError("Source identity or anchor mismatch "+n)
        refs.append(dict(video_id=Path(n).name.split(".")[0],sha256=h,span=[a,b]))
    return dict(anchors=refs,historical_displacement_required_in_description=True,
        internal_break_not_automatically_mss=True,day26_smt_structure_and_poi_context=True,
        october_cisd_contextual_addition=True,source_cisd_anchor=None,
        exact_displacement_threshold=None,source_equivalence_confirmed=False,**FLAGS)
def review(*,tape,side,structure,structure_observation_at,delivery,context):
    if type(side) is not int or side not in (-1,1):raise ValueError("Explicit direction required")
    if set(context)!={"prior_trend","reference_scope","known_at","evidence_ref"} or type(context["prior_trend"]) is not int or context["prior_trend"] not in (-1,1) or context["reference_scope"] not in ("internal","external","unknown") or not isinstance(context["evidence_ref"],str) or not context["evidence_ref"].strip():
        raise ValueError("Explicit context declaration required")
    cut=clock(tape["cut"]);at=clock(structure_observation_at)
    if structure.get("kind")!="protected_reference":raise ValueError("Explicit structural pair required")
    z=geometry(tape,at,side,structure)
    observed=clock(z["observed_at"])
    if not clock(context["known_at"])<=observed:raise ValueError("Context unavailable at structural observation")
    sec=structure["cadence_seconds"];rows,start,step=view(tape,cut,sec)
    if set(delivery)!={"series_start","series_end","high_low_reference","freeze"}:raise ValueError("Explicit delivery selection required")
    d=cisd(dict(tape=dict(instrument=tape["instrument"],feed_id=tape["feed_id"],
        provenance=tape["provenance"],cadence_seconds=sec,start=start.isoformat(),cut=(start+len(rows)*step).isoformat(),
        bars=[dict(timestamp=b["timestamp"],**{k+"_ticks":b[k] for k in ("open","high","low","close")}) for b in rows]),side=side,**delivery))
    def rel(v):
        return "unobserved" if v is None else "before" if clock(v)<observed else "after" if clock(v)>observed else "same_completed_bar"
    comparisons={k:dict(strict_close=v["observations"]["strict_close"],relation_to_structural_close=rel(v["observations"]["strict_close"]),
        wick=v["observations"]["wick"],available_at=v["available_at"]) for k,v in d["comparators"].items()}
    if context["reference_scope"]=="external":
        label="declared_continuation_context" if side==context["prior_trend"] else "declared_reversal_context"
    elif context["reference_scope"]=="internal":label="declared_internal_context_not_external_mss"
    else:label="reference_scope_unresolved"
    f=inspect(tape,cut,side,z,structure_observation_at)
    out=dict(format="fede_structure_delivery_comparison/v1",cut=cut.isoformat(),structure=z,context=context,
        context_label=label,delivery_review_sha256=d["review_sha256"],delivery_comparisons=comparisons,
        reference_lifecycle=f,context_is_reviewer_assertion=True,source_bos_selected=None,
        source_mss_selected=None,source_cisd_selected=None,source_protected_swing_selected=None,
        source_equivalence_confirmed=False,source_model_certified=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def fixture():
    from fede_october_reference_freshness456 import fixture as parent
    t=parent()["tape"]
    def stamp(n):return (clock(t["start"])+timedelta(seconds=n)).isoformat()
    return dict(tape=t,side=1,structure=dict(kind="protected_reference",cadence_seconds=15,
        break_pivot_bar=stamp(45),protected_pivot_bar=stamp(120),width=1),
        structure_observation_at=stamp(210),
        delivery=dict(series_start=stamp(90),series_end=stamp(120),high_low_reference=stamp(120),freeze=stamp(135)),
        context=dict(prior_trend=1,reference_scope="external",known_at=stamp(0),evidence_ref="synthetic declaration"))
def build():
    q=fixture();r=review(**q)
    return dict(section=457,source=documentary(),synthetic=r,
        synthetic_reversal_context=review(**dict(q,context=dict(q["context"],prior_trend=-1))),
        synthetic_internal_context=review(**dict(q,context=dict(q["context"],reference_scope="internal"))),
        source_example=False,no_new_backtest=True,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"))
    print("COMPARISONS",r["synthetic"]["delivery_comparisons"],"STRUCTURE",r["synthetic"]["structure"]["observed_at"],"SHA",digest(r),flush=True)

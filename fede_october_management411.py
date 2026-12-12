"""October source review and supplied-event risk accounting; independent of August."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
from fede_2026_october_profile import profile,clock,REPORT_SHA
from fede_2026_asia_pm_candidates import ROOT
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_2026_october_source_review409 import norm
from fede_local_journal_backup import write_new
from fede_local_journal_ui import strict_json

PUBLIC=ROOT/"reports/fede_october_management_section411_2026-12-12.json"
MANAGEMENT_SHA="f973de666e2899fead80e3a25020271bbf7494c3d1e2bfac3af3716861841b12"
CAPTION_SHA="01e1286eca07f7b53c737837e0cd682ca62b06795ad68cca7bde55eb86c14a2c"

def source():
    profile()
    raw=(ROOT/"reports/_source_caption_temp/section409/f95Gt3-iIvo.es-orig.vtt").read_bytes()
    if sha256(raw).hexdigest()!=CAPTION_SHA:raise ValueError("Caption identity mismatch")
    c=cues(raw)
    anchors=[(271,295,("agregando contratos","30 segundos","uno de 15","dos contratos mas")),
      (301,325,("sirve como soporte","agrego dos contratos","entrada se promedia")),
      (998,1044,("nuevo minimo","minimos de reaccion","vela que rompe")),
      (1045,1070,("quiebre estructura","cierre por encima","dos contratos mas")),
      (1070,1150,("no se pone nunca","entrada siempre se va a ir promediando","minimo protegido")),
      (1240,1305,("350 usd","600 en el dia","riesgo variable")),
      (1300,1368,("250 usd de base","500 usd de tope","no suelo entrar"))]
    for a,b,terms in anchors:
        if not all(t in norm(window(c,a,b)) for t in terms):raise ValueError("Source anchor missing: "+str(a))
    return dict(section=411,video_id="f95Gt3-iIvo",caption_sha256=CAPTION_SHA,parent_sha256=REPORT_SHA,
      spans=[list(x[:2]) for x in anchors],observations={
      "scale_in":"15s entry, optional 30s confirmation, later support FVG and structural break; quantities 2 or 2-3 illustrative.",
      "stop":"New reaction low, break/close beyond structure, protected low and newly formed FVG discussed; exact buffer and selector absent.",
      "breakeven":"Explicit rejection of automatic break-even during averaging/adding; distinct from August intermediate-reference management.",
      "variable_risk":"250 USD base and 500 USD top described; initial 250 usual, separate example 350 second trade with 600 daily loss budget.",
      "quality_context":["clear DOL","clear trend","manipulation","IFVG","protected low","unobstructed target path"]},
      example_amounts_usd=dict(base=250,top=500,second_trade=350,daily_loss=600),
      source_exact_size_rule=None,source_max_additions=None,source_protected_low_selector=None,
      source_universal_daily_limit=None,source_reentry_rule=None,source_exact_stop_buffer=None,
      independent_audio_review=False,source_profile_certified=False,execution_authorized=False)

def amount(x):
    if type(x) not in (str,int):raise ValueError("Exact integer or rational string required")
    try:v=Fraction(x)
    except (ValueError,ZeroDivisionError):raise ValueError("Invalid exact amount") from None
    if v<0:raise ValueError("Nonnegative amount required")
    return v

def integer(v):
    if type(v) is not int or not 0<v<10**9:raise ValueError("Positive integer required")
    return v

def ref(x):
    if not isinstance(x,str) or not x.strip():raise ValueError("Explicit reference required")
    return x

def review(q):
    """Only supplied acknowledged events, FIFO and cost scenarios; no broker or market inference."""
    profile()
    if digest(json.loads(PUBLIC.read_text(encoding="utf-8")))!=MANAGEMENT_SHA:raise ValueError("Management source identity mismatch")
    if set(q)!={"instrument","side","cut","plan","events"} or q["instrument"]!="MNQ" or type(q["side"]) is not int or q["side"] not in (-1,1):
        raise ValueError("Exact MNQ request and side required")
    cut=clock(q["cut"]);side=q["side"];p=q["plan"]
    if set(p)!={"known_at","evidence_ref","initial_stop_ticks","trade_budget_usd","daily_budget_usd","prior_daily_loss_usd","exit_fee_per_contract_usd","slippage_ticks"}:
        raise ValueError("Exact plan required")
    previous=clock(p["known_at"]);ref(p["evidence_ref"]);stop=integer(p["initial_stop_ticks"])
    cap,daily,prior,ef=(amount(p[k]) for k in ("trade_budget_usd","daily_budget_usd","prior_daily_loss_usd","exit_fee_per_contract_usd"))
    slip=p["slippage_ticks"]
    if previous>cut or cap<=0 or daily<=0 or type(slip) is not int or slip<0:raise ValueError("Invalid plan")
    if not isinstance(q["events"],list) or len(q["events"])>500:raise ValueError("Bounded event list required")
    lots=[];rows=[];seen=set();conf={};used=set();gross=paid=allocated=exitfees=Fraction(0);peak=Fraction(0)
    entered=closed=0;flat=False;known_previous=previous;realized_losses=Fraction(0)
    for e in q["events"]:
        if not isinstance(e,dict):raise ValueError("Event schema")
        kind=e.get("kind")
        extra={"confirmation":{"basis","reference_id"},"stop":{"stop_ticks","protected_reference","confirmation_id"},"entry":{"price_ticks","contracts","fee_usd","confirmation_id"},"exit":{"price_ticks","contracts","fee_usd"}}.get(kind)
        if extra is None or set(e)!={"id","kind","at","known_at","evidence_ref"}|extra:raise ValueError("Event schema")
        eid=ref(e["id"]);ref(e["evidence_ref"]);at,known=clock(e["at"]),clock(e["known_at"])
        if eid in seen or not previous<at<=known<=cut or known_previous>at:raise ValueError("Duplicate, ambiguous or future event")
        previous=at;known_previous=known;seen.add(eid)
        n=entered-closed
        def confirmed(cid):
            if not isinstance(cid,str) or cid not in conf or conf[cid]>at:raise ValueError("Prior known confirmation required")
        if kind=="confirmation":
            if not n or e["basis"] not in ("30s_ifvg","support_fvg","structure_close","protected_reference"):raise ValueError("Invalid management confirmation")
            ref(e["reference_id"]);conf[eid]=known
        elif kind=="stop":
            if not n:raise ValueError("Stop without open position")
            confirmed(e["confirmation_id"]);ref(e["protected_reference"]);new=integer(e["stop_ticks"])
            if side*(new-stop)<=0:raise ValueError("Stop must tighten in this comparison")
            stop=new
        elif kind=="entry":
            if flat:raise ValueError("Reentry after flat unsupported")
            px,num,fee=integer(e["price_ticks"]),integer(e["contracts"]),amount(e["fee_usd"])
            if side*(px-stop)<=0:raise ValueError("Stop not adverse to supplied entry")
            cid=e["confirmation_id"]
            if entered:
                confirmed(cid)
                if cid in used:raise ValueError("Confirmation already used for addition")
                used.add(cid)
            elif cid is not None:raise ValueError("Initial entry confirmation field must be null")
            lots.append([px,num,fee/num]);entered+=num;paid+=fee
        else:
            px,num,fee=integer(e["price_ticks"]),integer(e["contracts"]),amount(e["fee_usd"])
            if num>n:raise ValueError("Excess exit")
            before=gross-allocated-exitfees
            left=num
            for lot in lots:
                take=min(left,lot[1]);gross+=Fraction(side*(px-lot[0])*take,2);allocated+=lot[2]*take;lot[1]-=take;left-=take
                if not left:break
            closed+=num;paid+=fee;exitfees+=fee;flat=closed==entered
            realized_losses+=max(Fraction(0),before-(gross-allocated-exitfees))
        remaining=entered-closed;unallocated=sum((l[1]*l[2] for l in lots),Fraction(0))
        assert paid==allocated+exitfees+unallocated
        net=gross-allocated-exitfees
        # Signed net stop scenario, not guaranteed loss; positive gains do not fund new risk.
        open_cost=sum((Fraction(side*(l[0]-stop)+slip,2)*l[1]+(ef+l[2])*l[1] for l in lots),Fraction(0))
        conservative=sum((max(Fraction(0),Fraction(side*(l[0]-stop)+slip,2)+(ef+l[2]))*l[1] for l in lots),Fraction(0))
        exposure=realized_losses+conservative;peak=max(peak,exposure)
        rows.append(dict(event_id=eid,kind=kind,at=at.isoformat(),remaining=remaining,stop_ticks=stop if remaining else None,
            weighted_entry_ticks_exact=str(Fraction(sum(l[0]*l[1] for l in lots),remaining)) if remaining else None,
            realized_net_usd_exact=str(net),realized_loss_without_profit_credits_usd_exact=str(realized_losses),open_stop_cost_usd_exact=str(open_cost),
            conservative_exposure_usd_exact=str(exposure),within_trade_budget=exposure<=cap,
            within_daily_budget=prior+exposure<=daily))
    result=dict(format="fede_october_management_review/v1",input_sha256=digest(q),source_report_sha256=REPORT_SHA,management_source_sha256=MANAGEMENT_SHA,
        timeline=rows,peak_conservative_exposure_usd_exact=str(peak),trade_budget_usd_exact=str(cap),daily_budget_usd_exact=str(daily),
        within_trade_budget=peak<=cap,within_daily_budget=prior+peak<=daily,
        accounting="FIFO and MNQ $0.50/tick; conservative lot-level exposure without profit credits",
        engineering_constraints=["strict event chronology","known confirmations before additions","one addition per confirmation","tighten-only stop"],
        broker_protection_authenticated=False,source_selector_certified=False,source_budget_rule_certified=False,
        execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(result,review_sha256=digest(result))

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--request");p.add_argument("--output");a=p.parse_args()
    if a.request and a.output:
        with Path(a.request).open("rb") as f:raw=f.read(2*1024*1024+1)
        if len(raw)>2*1024*1024:raise ValueError("Request too large")
        r=review(strict_json(raw.decode("utf-8-sig")));write_new(a.output,json.dumps(r,indent=2).encode())
    elif not a.request and not a.output:
        r=source();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    else:p.error("Both request and output required")
    print(digest(r))

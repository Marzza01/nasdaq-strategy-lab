"""Explicit dated futures identity bound to supplied price prefixes.
No exchange lookup, rollover rule, or provider authentication is implied.
"""
import re
from fede_dossier_volume_evidence import price_prefixes,hash_prices
from fede_local_journal_store import digest
from fede_2026_opportunity_ledger_review import ident
FORMAT="fede_dossier_contract_evidence/v1"

def contract_id(value,instrument):
    if instrument not in ("MNQ","NQ") or not isinstance(value,str) or not re.fullmatch(
            re.escape(instrument)+r"[HMUZ][0-9]{4}",value):
        raise ValueError("Explicit dated contract with matching instrument and four-digit year required")
    if not 1900<=int(value[-4:])<=9999:raise ValueError("Invalid contract year")
    return value

def validate(request,packet):
    keys={"format","instrument","feed_id","contract","provenance","evidence_ref","price_prefix_sha256"}
    if not isinstance(packet,dict) or set(packet)!=keys or packet["format"]!=FORMAT:
        raise ValueError("Exact contract evidence packet required")
    if any(packet[k]!=request[k] for k in ("instrument","feed_id")):
        raise ValueError("Contract market identity mismatch")
    contract=contract_id(packet["contract"],request["instrument"])
    if packet["provenance"] not in ("synthetic_test","declared_dated_contract","declared_audited_intake"):
        raise ValueError("Explicit contract provenance required")
    ident(packet["evidence_ref"])
    prices={k:hash_prices(v) for k,v in price_prefixes(request).items()}
    if prices!=packet["price_prefix_sha256"]:raise ValueError("Contract price prefix binding mismatch")
    body=dict(format="fede_dossier_contract_review/v1",contract=contract,
        instrument=request["instrument"],feed_id=request["feed_id"],provenance=packet["provenance"],
        evidence_ref=packet["evidence_ref"],price_prefix_sha256=prices,evidence_sha256=digest(packet),
        provider_authenticated=False,contract_identity_authenticated=False,execution_authorized=False)
    return dict(body,review_sha256=digest(body))

def build(request,*,contract,provenance,evidence_ref):
    packet=dict(format=FORMAT,instrument=request["instrument"],feed_id=request["feed_id"],
        contract=contract,provenance=provenance,evidence_ref=evidence_ref,
        price_prefix_sha256={k:hash_prices(v) for k,v in price_prefixes(request).items()})
    validate(request,packet)
    return packet

def replay_with_contract(request,replay):
    if not isinstance(request,dict) or "contract_evidence" not in request:return replay(request)
    raw={k:v for k,v in request.items() if k!="contract_evidence"}
    result=replay(raw)
    return dict(result,contract_review=validate(raw,request["contract_evidence"]))

def check_revision(old,new):
    if "contract_evidence" in old and old["contract_evidence"]!=new.get("contract_evidence"):
        raise ValueError("Contract evidence changed; use new dossier")

"""Versioned CME calendar guard for Fede's fixed NY civil-date windows.

Published roll dates define an engineering lead-contract policy, not volume
leadership or trading advice. Holiday ranges are conservative exclusions,
not exact MNQ market hours. No network calls or orders.
"""
from datetime import date,timedelta
from fede_2026_opportunity_ledger_review import bounds
from fede_2026_bound_context_review import digest

VERSION="cme_us_equity_snapshot_2026-12-10_v1"
ROLL_URL="https://www.cmegroup.com/trading/equity-index/rolldates.html"
HOLIDAY_URL="https://www.cmegroup.com/trading-hours"
HOURS_URL="https://www.cmegroup.com/markets/equities/sp-500-and-nasdaq-100-futures.html"
FIRST=date(2026,1,1)
LAST=date(2027,12,31)
# Published U.S. equity index calendar, including June 2026 exception.
ROLLS=(
 ("MNQH2026","2026-03-16","2026-03-20","MNQM2026"),
 ("MNQM2026","2026-06-15","2026-06-18","MNQU2026"),
 ("MNQU2026","2026-09-14","2026-09-18","MNQZ2026"),
 ("MNQZ2026","2026-12-14","2026-12-18","MNQH2027"),
 ("MNQH2027","2027-03-15","2027-03-19","MNQM2027"),
 ("MNQM2027","2027-06-14","2027-06-18","MNQU2027"),
 ("MNQU2027","2027-09-13","2027-09-17","MNQZ2027"),
 ("MNQZ2027","2027-12-13","2027-12-17","MNQH2028"),
)
HOLIDAYS=(
 ("2025-12-31","2026-01-02","New Year"),
 ("2026-01-18","2026-01-20","MLK"),
 ("2026-02-15","2026-02-17","Presidents Day"),
 ("2026-04-02","2026-04-04","Good Friday"),
 ("2026-05-24","2026-05-26","Memorial Day"),
 ("2026-06-18","2026-06-19","Juneteenth"),
 ("2026-07-03","2026-07-05","Independence Day"),
 ("2026-09-06","2026-09-08","Labor Day"),
 ("2026-11-26","2026-11-28","Thanksgiving"),
 ("2026-12-24","2026-12-26","Christmas"),
 ("2026-12-31","2027-01-03","New Year"),
 ("2027-01-17","2027-01-19","MLK"),
 ("2027-02-14","2027-02-16","Presidents Day"),
 ("2027-03-26","2027-03-28","Good Friday"),
 ("2027-05-30","2027-06-01","Memorial Day"),
 ("2027-06-17","2027-06-18","Juneteenth"),
 ("2027-07-04","2027-07-06","Independence Day"),
 ("2027-09-05","2027-09-07","Labor Day"),
 ("2027-11-24","2027-11-26","Thanksgiving"),
 ("2027-12-24","2027-12-26","Christmas"),
 ("2027-12-31","2027-12-31","New Year review"),
)
def snapshot():
    return dict(version=VERSION,coverage_start=FIRST.isoformat(),coverage_end=LAST.isoformat(),
        sources=[ROLL_URL,HOLIDAY_URL,HOURS_URL],rolls=[list(x) for x in ROLLS],
        holiday_review_ranges=[list(x) for x in HOLIDAYS],
        roll_policy="lead month from customary roll trading date, including prior evening; no intraday mixing",
        holiday_policy="exclude civil or nominal trading date overlapping published ranges; exact product hours not asserted")
def review(day,session,contract):
    if type(day) is not date:raise ValueError("NY civil date required")
    start,end=bounds(day,session)
    trade=day+timedelta(days=1) if session=="ASIA_PM" else day
    blockers=[]
    if not FIRST<=day<=LAST or not FIRST<=trade<=LAST:blockers.append("calendar_outside_snapshot")
    weekday=day.weekday()
    if (session=="NY_AM" and weekday>=5) or (session=="ASIA_PM" and weekday in (4,5)):
        blockers.append("regular_weekend_closed")
    hits=[name for a,b,name in HOLIDAYS if any(date.fromisoformat(a)<=d<=date.fromisoformat(b) for d in (day,trade))]
    if hits:blockers.append("holiday_product_hours_unverified")
    lead="MNQH2026"
    for previous,roll,expiry,next_contract in ROLLS:
        if trade>=date.fromisoformat(roll):lead=next_contract
    if "calendar_outside_snapshot" in blockers:lead=None
    if lead is not None and contract!=lead:blockers.append("contract_not_selected_lead")
    if lead is None:blockers.append("contract_selection_unresolved")
    expiry=next((e for c,r,e,n in ROLLS if c==contract),None)
    if expiry is not None and trade>=date.fromisoformat(expiry):
        blockers.append("expiration_date_or_later")
    return dict(calendar_version=VERSION,calendar_sha256=digest(snapshot()),day=day.isoformat(),session=session,
        nominal_trading_date=trade.isoformat(),nominal_not_exchange_authenticated=True,
        prefix_start=(start-timedelta(minutes=120)).isoformat(),start=start.isoformat(),end=end.isoformat(),
        contract=contract,policy_lead_contract=lead,listed_expiration_date=expiry,
        holiday_review_names=hits,blockers=blockers,calendar_permits_observation=not blockers,
        exact_holiday_hours_verified=False,actual_volume_lead_verified=False,provider_authenticated=False,
        execution_authorized=False)

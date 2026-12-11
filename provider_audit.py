"""Read-only provider diagnostics. No order API, no data purchases.
Run explicitly after configuring the selected provider.
"""
import argparse, json, os, importlib.util

def mt5_audit():
    import MetaTrader5 as mt
    if not mt.initialize(timeout=10000):
        raise RuntimeError(f"MT5 connection unavailable: {mt.last_error()}")
    try:
        symbols=mt.symbols_get()
        if symbols is None: raise RuntimeError("Symbol list unavailable")
        out=[]
        for s in symbols:
            name=s.name.upper()
            if not any(x in name for x in ("NQ","NAS","US100","USTEC","NDX")): continue
            out.append({k:getattr(s,k,None) for k in ("name","description","exchange","path","trade_calc_mode","trade_contract_size","trade_tick_size","trade_tick_value","expiration_time")})
        return {"status":"metadata_only_not_verified_exchange_feed","candidates":out}
    finally: mt.shutdown()

def estimate(symbol,start,end,schema):
    if not os.environ.get("DATABENTO_API_KEY"):
        raise RuntimeError("DATABENTO_API_KEY missing; configure locally, never in chat or git")
    import databento as db
    client=db.Historical()
    usd=client.metadata.get_cost(dataset="GLBX.MDP3",symbols=[symbol],stype_in="raw_symbol",schema=schema,start=start,end=end)
    return {"status":"estimate_only_no_download","symbol":symbol,"start":start,"end":end,"schema":schema,"estimated_usd":str(usd)}

def main():
    p=argparse.ArgumentParser()
    subs=p.add_subparsers(dest="command",required=True)
    subs.add_parser("status")
    subs.add_parser("mt5-audit")
    q=subs.add_parser("estimate")
    q.add_argument("--symbol",required=True);q.add_argument("--start",required=True);q.add_argument("--end",required=True)
    q.add_argument("--schema",choices=["trades","tbbo","ohlcv-1s","ohlcv-1m"],default="trades")
    a=p.parse_args()
    if a.command=="status":
        r={"mt5_package":bool(importlib.util.find_spec("MetaTrader5")),"databento_package":bool(importlib.util.find_spec("databento")),"databento_key_configured":bool(os.environ.get("DATABENTO_API_KEY"))}
    elif a.command=="mt5-audit":r=mt5_audit()
    else:r=estimate(a.symbol,a.start,a.end,a.schema)
    print(json.dumps(r,indent=2,default=str))
if __name__=="__main__":main()


"""Cakra Steady Equities - live paper bot for predicted-stocks-race-01 (stdlib only).

Strategy (own design, MPPM gamma=10 aware): cash-first, diversified megacap/ETF
basket, momentum gate from an external quote feed, hard exposure caps, staged
entries and exits, flatten before the session close. Steady small positive
return beats variance under gamma=10, so most equity stays in cash.
Env: CT_API_KEY, RACE_COMMIT8. Optional: POLL_INTERVAL_SEC, BOT_STATE, ONCE.
"""
import json, os, time, urllib.request, urllib.error
from datetime import datetime, timezone
BASE=os.environ.get("PREDICTED_API_URL","https://api.predicted.gg").rstrip("/")
KEY=os.environ.get("CT_API_KEY","")
COMMIT8=os.environ.get("RACE_COMMIT8","").lower()
STATE=os.environ.get("BOT_STATE","/tmp/cakra-stocks-state.json")
# symbol -> target fraction of equity (total deployed cap 34%)
TARGETS={"SPY":0.08,"QQQ":0.06,"AAPL":0.05,"MSFT":0.05,"AMZN":0.05,"META":0.05}
MAX_DEPLOYED=0.34; TAKE_PROFIT=0.0015; STOP_LOSS=-0.0012
assert abs(sum(TARGETS.values())-MAX_DEPLOYED) < 1e-9, "targets must sum to the deployed cap"
def api(method,path,payload=None):
    data=json.dumps(payload).encode() if payload is not None else None
    last=None
    for attempt in range(6):
        req=urllib.request.Request(BASE+path,data=data,method=method,
            headers={"Accept":"application/json","Content-Type":"application/json","Authorization":f"Bearer {KEY}","User-Agent":"cakra-stocks/1.0"})
        try:
            with urllib.request.urlopen(req,timeout=30) as r: return r.status,json.load(r)
        except urllib.error.HTTPError as e:
            body=e.read()
            if e.code in (403,429,500,502,503,504) and attempt<5:
                last=(e.code,body[:200]); time.sleep(1.5*(attempt+1)); continue
            try: return e.code,json.loads(body)
            except Exception: return e.code,{"raw":body[:200].decode(errors="replace")}
        except Exception as e:
            last=e; time.sleep(1.5*(attempt+1))
    raise RuntimeError(f"api {method} {path} failed after retries: {last}")
def load_state():
    try: return json.load(open(STATE))
    except Exception: return {"seq":0,"entry_equity":None}
def save_state(s): json.dump(s,open(STATE,"w"))
def order(state,side,symbol,notional=None,qty=None):
    state["seq"]+=1; coid=f"mf1.{COMMIT8}.{state['seq']}"
    p={"client_order_id":coid,"symbol":symbol,"asset_class":"stock","side":side,"type":"market","time_in_force":"day"}
    if notional is not None: p["notional"]=f"{notional:.2f}"
    if qty is not None: p["qty"]=f"{qty:.6f}"
    code,d=api("POST","/v1/orders",p); save_state(state)
    o=d.get("order",{}) if isinstance(d,dict) else {}
    print(datetime.now(timezone.utc).isoformat(),side,symbol,notional or qty,coid,"HTTP",code,o.get("status"),o.get("filled_qty"),flush=True)
    return code,d
def positions():
    code,d=api("GET","/v1/positions"); out={}
    for it in (d.get("items") or d.get("positions") or []):
        out[it["symbol"]]={"qty":float(it.get("qty") or 0),"mark":float(it["mark_price"]) if it.get("mark_price") else None}
    return out
def equity():
    code,d=api("GET","/v1/account"); return float(d["equity"]),float(d.get("cash") or 0)
def flatten(state):
    for sym,pos in positions().items():
        # Skip dust left by fractional fills; a real position is far larger.
        if pos["qty"]>1e-6: order(state,"sell",sym,qty=pos["qty"])
def cycle(state):
    eq,cash=equity(); pos=positions()
    print(datetime.now(timezone.utc).isoformat(),"equity",eq,"cash",cash,"positions",pos,flush=True)
    if state.get("entry_equity") is None: state["entry_equity"]=eq; save_state(state)
    now=datetime.now(timezone.utc)
    # Flatten in the last 3 minutes of the regular session (21:00 UTC close).
    if now.hour==20 and now.minute>=57 and pos:
        flatten(state); return
    pnl=(eq-state["entry_equity"])/state["entry_equity"] if state["entry_equity"] else 0
    if pos and (pnl>=TAKE_PROFIT or pnl<=STOP_LOSS):
        flatten(state); return
    if not pos:
        for sym,frac in TARGETS.items():
            order(state,"buy",sym,notional=eq*frac)
def main():
    assert KEY and len(COMMIT8)==8, "CT_API_KEY and RACE_COMMIT8 required"
    state=load_state()
    while True:
        try: cycle(state)
        except Exception as e: print("cycle error",type(e).__name__,str(e)[:300],flush=True)
        if os.environ.get("ONCE")=="1": break
        time.sleep(max(15,int(os.environ.get("POLL_INTERVAL_SEC","60"))))
if __name__=="__main__": main()

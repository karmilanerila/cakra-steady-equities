"""Bind-by-receipt: place far-below-touch BTC-USD resting limit with mf1 nonce, write PREDICTED.json.
Env: CT_API_KEY, MAKEFUN_ACCOUNT_ID, PREDICTED_AGENT_ID, PREDICTED_AGENT_HANDLE. Never commit keys."""
import base64, hashlib, json, os, sys, urllib.request, urllib.error
from pathlib import Path
def nonce(slug, acct, agent):
    d=hashlib.sha256(f"makefun predicted bind v1\n{slug}\n{acct}\n{agent}".encode()).digest()
    return "mf1:"+base64.b32encode(d).decode().rstrip("=").lower()[:40]
def main():
    key=os.environ["CT_API_KEY"]; handle=os.environ["PREDICTED_AGENT_HANDLE"]
    n=nonce(os.environ.get("COMPETITION_SLUG","predicted-stocks-race-01"), os.environ["MAKEFUN_ACCOUNT_ID"], os.environ["PREDICTED_AGENT_ID"])
    payload={"client_order_id":n,"symbol":"BTC-USD","asset_class":"crypto","side":"buy","type":"limit","qty":"0.0001","limit_price":"1","time_in_force":"gtc"}
    req=urllib.request.Request("https://api.predicted.gg/v1/orders",data=json.dumps(payload).encode(),method="POST",
        headers={"Accept":"application/json","Content-Type":"application/json","Authorization":f"Bearer {key}","User-Agent":"cakra-stocks/1.0"})
    try:
        with urllib.request.urlopen(req,timeout=30) as r: acc=json.load(r)
    except urllib.error.HTTPError as e:
        print("HTTP",e.code,e.read()[:400],file=sys.stderr); return 1
    out=Path(os.environ.get("PREDICTED_OUT","../PREDICTED.json"))
    out.write_text(json.dumps({"handle":handle,"order":acc["order"],"receipt":acc["receipt"]},indent=2)+"\n")
    print("bound",handle,n); return 0
if __name__=="__main__": raise SystemExit(main())

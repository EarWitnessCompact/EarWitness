"""Query JLCPCB's public parts search (stock/price), save raw records.
Usage: python3 -I jlc_query.py out.json KEYWORD [KEYWORD ...]"""
import json, sys, time, urllib.request
URL = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
KEEP = ("componentCode", "componentModelEn", "componentBrandEn", "componentSpecificationEn",
        "componentLibraryType", "stockCount", "canPresaleNumber", "componentPrices", "describe", "dataManualUrl")
out, kws = sys.argv[1], sys.argv[2:]
res = {"queried_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "results": {}}
for kw in kws:
    body = json.dumps({"keyword": kw, "currentPage": 1, "pageSize": 25}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    d = json.load(urllib.request.urlopen(req, timeout=30))
    recs = [{k: r.get(k) for k in KEEP} for r in ((d.get("data") or {}).get("componentPageInfo", {}).get("list") or [])]
    res["results"][kw] = recs
    print(f"== {kw}: {len(recs)}")
    for r in recs:
        p = r["componentPrices"] or []
        print(f"  {r['componentCode']:11} {str(r['componentModelEn'])[:26]:26} {str(r['componentSpecificationEn'])[:18]:18} "
              f"stock={r['stockCount']:<7} $={p[0]['productPrice'] if p else None}")
    time.sleep(1)
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)

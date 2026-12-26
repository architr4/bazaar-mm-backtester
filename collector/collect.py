import json, sqlite3, time, urllib.request
from datetime import datetime, timezone

URL = "https://api.hypixel.net/v2/skyblock/bazaar"
conn = sqlite3.connect("data/bazaar.db")
conn.execute("CREATE TABLE IF NOT EXISTS snapshots (ts TEXT, item TEXT, bids TEXT, asks TEXT)")

def poll():
    req = urllib.request.Request(URL, headers={"User-Agent": "architr4-bazaar-mm/0.1"})
    products = json.loads(urllib.request.urlopen(req, timeout=15).read())["products"]
    ranked = sorted(
        products.items(),
        key=lambda kv: kv[1].get("quick_status", {}).get("sellMovingWeek", 0),
        reverse=True,
    )[:20]
    ts = datetime.now(timezone.utc).isoformat()
    rows, jsonl = [], []
    for item_id, payload in ranked:
        bids = payload.get("buy_summary", [])[:5]
        asks = payload.get("sell_summary", [])[:5]
        rows.append((ts, item_id, json.dumps(bids), json.dumps(asks)))
        jsonl.append(json.dumps({"ts": ts, "item": item_id, "bids": bids, "asks": asks}))
    with conn:
        conn.executemany("INSERT INTO snapshots VALUES (?, ?, ?, ?)", rows)
    with open("data/snapshots.jsonl", "a", encoding="utf-8") as f:
        f.write("\n".join(jsonl) + "\n")

if __name__ == "__main__":
    while True:
        try:
            poll()
            print("logged 20 items", datetime.now(timezone.utc).isoformat())
        except Exception as e:
            print("poll error:", e)
        time.sleep(45)

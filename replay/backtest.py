import json, sqlite3
from collections import defaultdict

TAX_RATE = 0.0125

conn = sqlite3.connect("data/bazaar.db")
rows = conn.execute("SELECT ts, item, bids, asks FROM snapshots ORDER BY ts, item").fetchall()

by_item = defaultdict(list)
skipped_empty = 0

for ts, item, buy_sum_raw, sell_sum_raw in rows:
    asks = json.loads(buy_sum_raw)   # buy_summary = sell offers (ask side)
    bids = json.loads(sell_sum_raw)  # sell_summary = buy orders (bid side)
    if not bids or not asks:
        skipped_empty += 1
        continue
    best_bid = bids[0]["pricePerUnit"]
    best_ask = asks[0]["pricePerUnit"]
    bid_qty = bids[0].get("amount", 0)
    ask_qty = asks[0].get("amount", 0)
    gross = best_ask - best_bid
    net = best_ask * (1.0 - TAX_RATE) - best_bid
    mid = (best_ask + best_bid) / 2
    net_rel = net / mid if mid else 0.0
    by_item[item].append((ts, best_bid, best_ask, bid_qty, ask_qty, gross, net, net_rel))

print(f"rows={len(rows)} two_sided={sum(len(v) for v in by_item.values())} skipped={skipped_empty}")
for item, series in sorted(by_item.items(), key=lambda kv: kv[1][-1][7], reverse=True):
    _, bid, ask, bq, aq, gross, net, net_rel = series[-1]
    print(f"{item:24s} n={len(series):3d} bid={bid:6.2f}({bq:5.0f}) ask={ask:6.2f}({aq:5.0f}) net={net:6.2f} net%={net_rel*100:6.2f}%")

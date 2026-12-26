import json, sqlite3
from collections import defaultdict

TAX_RATE = 0.0125  # 1.25% standard Bazaar tax; adjust if needed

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
    gross_spread = best_ask - best_bid
    net_ask = best_ask * (1.0 - TAX_RATE)
    net_spread = net_ask - best_bid
    mid = (best_ask + best_bid) / 2
    by_item[item].append((ts, best_bid, best_ask, gross_spread, net_spread, net_spread / mid if mid else 0.0))

print(f"total rows: {len(rows)} | two-sided: {sum(len(v) for v in by_item.values())} | skipped: {skipped_empty}")
for item, series in sorted(by_item.items(), key=lambda kv: kv[1][-1][5], reverse=True):
    _, bid, ask, gross, net, net_rel = series[-1]
    print(f"{item:24s} n={len(series):3d} bid={bid:6.2f} ask={ask:6.2f} gross={gross:6.2f} net={net:6.2f} net%={net_rel*100:6.2f}%")

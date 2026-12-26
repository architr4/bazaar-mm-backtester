import json, sqlite3
from collections import defaultdict

conn = sqlite3.connect("data/bazaar.db")
rows = conn.execute("SELECT ts, item, bids, asks FROM snapshots ORDER BY ts, item").fetchall()

by_item = defaultdict(list)
skipped_empty = 0

for ts, item, bids_raw, asks_raw in rows:
    bids = json.loads(bids_raw)
    asks = json.loads(asks_raw)
    if not bids or not asks:
        skipped_empty += 1
        continue
    best_bid = bids[0]["pricePerUnit"]
    best_ask = asks[0]["pricePerUnit"]
    spread = best_ask - best_bid
    mid = (best_ask + best_bid) / 2
    by_item[item].append((ts, best_bid, best_ask, spread, spread / mid if mid else 0.0))

print(f"total rows: {len(rows)} | two-sided snapshots: {sum(len(v) for v in by_item.values())} | skipped one-sided: {skipped_empty}")
for item, series in sorted(by_item.items()):
    latest = series[-1]
    print(f"{item:24s} n={len(series):3d} bid={latest[1]} ask={latest[2]} spread={latest[3]:.4f} rel={latest[4]*100:.2f}%")

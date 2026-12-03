# SPDX-License-Identifier: Apache-2.0
# Window-scope pipe: one summary record per window frame.
def process(item, params):
    items = item["items"]
    total = 0
    for v in items:
        total += v
    return {"index": item["window"]["index"], "partial": item["window"]["partial"], "count": len(items), "sum": total}

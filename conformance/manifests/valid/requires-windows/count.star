# SPDX-License-Identifier: Apache-2.0
def process(item, params):
    return {"index": item["window"]["index"], "partition": item["window"]["partition"], "count": len(item["items"])}

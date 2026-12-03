# SPDX-License-Identifier: Apache-2.0
def process_batch(items, params):
    mode = params["mode"]
    if mode == "list":
        return items
    if mode == "tuple":
        return tuple(items)
    if mode == "none":
        return None
    if mode == "emit":
        for item in items:
            emit("out", item)
        return []
    if mode == "dict":
        return {"items": items}
    return "not a list"

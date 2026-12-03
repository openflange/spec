# SPDX-License-Identifier: Apache-2.0
def process_batch(items, params):
    if len(items) == 0:
        fail("an empty slice was delivered")
    if len(items) > 4:
        fail("a slice longer than the declared maxItems was delivered: %d" % len(items))
    words = []
    for item in items:
        if type(item) != "string":
            if enabled("rejected"):
                emit("rejected", {"value": item, "reason": "not a string"})
            continue
        words.extend(item.split())
    return words

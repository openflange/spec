# SPDX-License-Identifier: Apache-2.0
def process_batch(items, params):
    out = []
    for s in items:
        if s == "drop":
            continue
        out.append(s.upper())
        if s == "twice":
            out.append(s.upper())
    return out

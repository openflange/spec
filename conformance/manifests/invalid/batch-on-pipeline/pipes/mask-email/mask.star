# SPDX-License-Identifier: Apache-2.0
def _invalid(item):
    if type(item) != "string":
        return "not a string"
    if item.count("@") != 1:
        return "expected exactly one @"
    local, _, domain = item.rpartition("@")
    if local == "":
        return "empty local part"
    if domain == "":
        return "empty domain"
    for c in item.codepoints():
        if c.isspace():
            return "contains whitespace"
    return None

def process(item, params):
    ch = params["character"]
    if len(list(ch.codepoints())) != 1:
        fail("parameter character must be exactly one Unicode code point")
    reason = _invalid(item)
    if reason != None:
        emit("rejected", {"value": item, "reason": reason})
        return None
    local, _, domain = item.rpartition("@")
    cps = list(local.codepoints())
    n = len(cps)
    f = params["preserveFirst"]
    l = params["preserveLast"]
    if n > f + l:
        masked = "".join(cps[:f]) + ch * (n - f - l) + "".join(cps[n - l:])
    else:
        masked = ch * n
    emit("email", masked + "@" + domain)
    return None

import json, sys
for line in sys.stdin:
    req = json.loads(line)
    with open(req["input"]) as src, open(req["output"], "w") as dst:
        for row in src:
            dst.write(row)
    print('{"ok": true}', flush=True)

# SPDX-License-Identifier: Apache-2.0
# Batch-mode script: called once per slice with a list of items.
def domain(email):
    return email.rpartition("@")[2]

def process_batch(items, params):
    return [domain(e) for e in items]

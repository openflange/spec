# SPDX-License-Identifier: Apache-2.0
def process(item, params):
    if item == params["marker"]:
        fail("marker item reached: " + str(item))
    return item

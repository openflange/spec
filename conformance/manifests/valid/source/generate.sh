#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
i=0
while [ "$i" -lt "${OPENFLANGE_PARAM_COUNT:-10}" ]; do echo "$i"; i=$((i+1)); done

#!/bin/bash
cd "$(dirname "$0")"
for m in "$@"; do ./prev9.sh $m; done
echo done > chain9.done

#!/bin/bash
cd "$(dirname "$0")"
mkdir -p raw8q
for m in "$@"; do RAW=raw8q ../../d/work/venv/bin/python render_v8.py $m 0,0.5,1 400 20 light q > log_q8_$m.txt 2>&1; done
echo done > q8_$1.done

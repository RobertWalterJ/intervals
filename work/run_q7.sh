#!/bin/bash
cd "$(dirname "$0")"
for m in "$@"; do RAW=raw7q ../../d/work/venv/bin/python render_v7.py $m 0,0.5,1 400 20 light q > log_q7_$m.txt 2>&1; done
echo done > q7_$1.done

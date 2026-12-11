#!/bin/bash
cd "$(dirname "$0")"
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
for m in "$@"; do RAW=raw7q ../../d/work/venv/bin/python render_v7.py $m $T13 400 8 light c > log_c7_$m.txt 2>&1; done
echo done > c7_$1.done

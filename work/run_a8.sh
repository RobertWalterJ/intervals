#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
mkdir -p raw8a
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
for m in "$@"; do
  [ -f a8_$m.done ] || { SKIP=1 RAW=raw8a $PY render_v8.py $m $T13 960 16 light a > log_a8_$m.txt 2>&1 && echo done > a8_$m.done; }
done

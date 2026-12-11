#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
for m in happy_baby savasana; do
  while [ ! -f a8_$m.done ]; do ./run_a8.sh $m; done
  $PY treat_b2.py $m > log_b2b_$m.txt 2>&1
  RAW=raw8q $PY render_v8.py $m $T13 400 8 light c > log_c8_$m.txt 2>&1
done
echo done > b2b.done

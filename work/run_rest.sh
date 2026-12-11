#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
for m in "$@"; do
  [ -f a7_$m.done ] || { SKIP=1 RAW=raw7a $PY render_v7.py $m $T13 1280 32 light a > log_a7_$m.txt 2>&1 && echo done > a7_$m.done; }
  [ -f a7_$m.done ] && $PY treat_b1.py $m > log_b1_$m.txt 2>&1 && echo done > b1_$m.done
done
RAW=raw7q $PY render_v7.py sl_calf_raise $T13 400 8 light c > log_c7_sl_calf_raise.txt 2>&1
$PY treat_b1.py contact > log_b1_contact.txt 2>&1
echo done > rest.done

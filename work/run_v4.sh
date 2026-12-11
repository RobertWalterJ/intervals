#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
$PY render_v4.py split_squat 1 800 64 light r > log_v4r.txt 2>&1
V3=1 $PY render_v4.py split_squat 1 800 64 light r > log_v4r3.txt 2>&1
for m in split_squat side_plank pigeon downward_dog tibialis_raise; do
  $PY render_v4.py $m 0,0.1667,0.3333,0.5,0.6667,0.8333,1 800 64 light,dark f > log_v4_$m.txt 2>&1
  $PY render_v4.py $m 1 400 40 light h > log_v4h_$m.txt 2>&1
done
echo done > v4.done

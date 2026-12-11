#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
$PY render_v5.py split_squat 1 800 64 light r > log_v5r.txt 2>&1
for m in split_squat pigeon side_plank downward_dog; do
  $PY render_v5.py $m 0,0.1667,0.3333,0.5,0.6667,0.8333,1 800 64 light,dark f > log_v5_$m.txt 2>&1
done
$PY render_v5.py pigeon 1 400 40 light h > log_v5h_pigeon.txt 2>&1
$PY render_v5.py side_plank 1 400 40 light h > log_v5h_side_plank.txt 2>&1
echo done > v5.done

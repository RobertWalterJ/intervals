#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
export KAI=kai_v5
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
T7=0,0.1667,0.3333,0.5,0.6667,0.8333,1
$PY render_v5k.py split_squat 1 800 64 light r > log_v5r.txt 2>&1
for m in downward_dog side_plank tibialis_raise split_squat pigeon; do
  $PY render_v5k.py $m $T13 800 64 light f > log_v5_${m}_light.txt 2>&1
  $PY render_v5k.py $m $T7 800 64 dark f > log_v5_${m}_dark.txt 2>&1
done
$PY render_v5k.py pigeon 1 400 40 light h > log_v5h_pigeon.txt 2>&1
$PY render_v5k.py side_plank 1 400 40 light h > log_v5h_side_plank.txt 2>&1
echo done > v5f.done

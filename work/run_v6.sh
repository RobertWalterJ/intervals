#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
export KAI=kai_v6 RAW=raw6
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
T7=0,0.1667,0.3333,0.5,0.6667,0.8333,1
REFCHAR=kai_v6 REFTAG=k $PY render_v6.py split_squat 1 800 64 light r > log_v6r.txt 2>&1
for m in downward_dog side_plank tibialis_raise; do
  $PY render_v6.py $m $T13 800 64 light f > log_v6_${m}_light.txt 2>&1
  $PY render_v6.py $m $T7 800 64 dark f > log_v6_${m}_dark.txt 2>&1
done
for m in downward_dog side_plank tibialis_raise; do $PY render_v6.py $m $T13 800 64 light c > log_v6c_${m}.txt 2>&1; done
echo done > v6.done

#!/bin/bash
cd "$(dirname "$0")"
for m in split_squat side_plank downward_dog pigeon tibialis_raise; do
  ../../d/work/venv/bin/python render_v3.py $m 0,0.1667,0.3333,0.5,0.6667,0.8333,1 800 64 light,dark f > log_v3_$m.txt 2>&1
  ../../d/work/venv/bin/python render_v3.py $m 1 400 40 light h > log_v3h_$m.txt 2>&1
done
echo done > v3.done

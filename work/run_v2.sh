#!/bin/bash
cd "$(dirname "$0")"
for m in downward_dog pigeon tibialis_raise split_squat side_plank; do
  ../../d/work/venv/bin/python render_v2.py $m 0,0.1667,0.3333,0.5,0.6667,0.8333,1 800 64 light,dark f > log_v2_$m.txt 2>&1
done
echo done > v2.done

#!/bin/bash
cd "$(dirname "$0")"
while [ ! -f a8_seated_breath.done ]; do sleep 20; done
./run_a8.sh happy_baby
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
for m in seated_breath savasana warrior_1 supine_twist happy_baby ankle_rocker incline_pushup reverse_lunge dead_bug sl_glute_bridge; do RAW=raw8q ../../d/work/venv/bin/python render_v8.py $m $T13 400 8 light c > log_c8_$m.txt 2>&1; done
echo done > tail8.done

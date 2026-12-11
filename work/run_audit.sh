#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
mkdir -p audit_done
for m in happy_baby dead_bug squat_bw split_squat reverse_lunge bridge_pose sl_glute_bridge sl_calf_raise tibialis_raise incline_pushup bird_dog plank side_plank warrior_1 warrior_2 chair_pose cat_cow ankle_rocker low_lunge half_split pigeon supine_twist downward_dog savasana seated_breath; do
  [ -f audit_done/$m ] && continue
  T=0,0.25,0.5,0.75,1; [ $m = happy_baby ] && T=0,0.5,1; [ $m = dead_bug ] && T=0,0.125,0.25,0.34,0.375,0.5,0.625,0.75,0.84,0.875
  RAW=raw8q nice -n 5 $PY render_v8.py $m $T 400 8 light j > log_j_$m.txt 2>&1 && touch audit_done/$m
done
echo done > audit.done

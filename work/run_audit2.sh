#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
while [ ! -f fix_all.done ]; do sleep 20; done
mkdir -p audit2_done
for m in split_squat reverse_lunge sl_calf_raise tibialis_raise cat_cow ankle_rocker low_lunge pigeon savasana seated_breath happy_baby dead_bug; do
  [ -f audit2_done/$m ] && continue
  T=0,0.25,0.5,0.75,1; [ $m = happy_baby ] && T=0,0.25,0.5,0.75; [ $m = dead_bug ] && T=0,0.125,0.25,0.34,0.375,0.5,0.625,0.75,0.84,0.875
  RAW=raw8q $PY render_v8.py $m $T 400 8 light j > log_j_$m.txt 2>&1 && touch audit2_done/$m
done
python3 audit.py > audit_table.txt 2>&1
echo done > audit2.done
pkill -CONT -f "render_v8.py dead_bug"

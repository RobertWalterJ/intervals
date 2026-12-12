#!/bin/bash
# batch 3B finals: 13 frames per move into raw10a at 960 px / 16 samples (resumable: SKIP=1 and .done markers),
# then motion check (c), joint audit (j), normal copy (treat_b2, RAWA=raw10a) and fade copy (treat_fade, which looks in raw10a too).
# usage: ./run_b3b.sh [moves...]   (no arguments: all ten)   Launch with: (setsid nohup ./run_b3b.sh > /dev/null 2>&1 &)
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
mkdir -p raw10a raw10q
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
MOVES="$@"; [ -z "$MOVES" ] && MOVES="sit_to_stand step_up bulgarian_split sl_rdl good_morning bent_knee_calf fire_hydrant chair_dip mountain_climber squat_jump"
for m in $MOVES; do
  [ -f b3b_$m.done ] && continue
  [ -f b3br_$m.done ] || { SKIP=1 RAW=raw10a $PY render_v8.py $m $T13 960 16 light a > log_b3b_$m.txt 2>&1 && echo done > b3br_$m.done; }
  [ -f b3br_$m.done ] || continue
  RAW=raw10q $PY render_v8.py $m $T13 400 8 light c > log_b3bc_$m.txt 2>&1
  RAW=raw10q $PY render_v8.py $m 0,0.25,0.5,0.75,1 400 8 light j > log_j10f_$m.txt 2>&1
  RAWA=raw10a $PY treat_b2.py $m > log_b3bt_$m.txt 2>&1 && REDO=1 $PY treat_fade.py $m > log_b3bf_$m.txt 2>&1 && echo done > b3b_$m.done
done
echo done > b3b_all.done

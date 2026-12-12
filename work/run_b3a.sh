#!/bin/bash
# batch 3A finals: 13 frames per move into raw9a at 960 px / 16 samples (resumable: SKIP=1 and .done markers),
# then motion check (c), joint audit (j), normal copy (treat_b2, RAWA=raw9a) and fade copy (treat_fade, which now looks in raw9a first).
# usage: ./run_b3a.sh [moves...]   (no arguments: all ten)   Launch with: (setsid nohup ./run_b3a.sh > /dev/null 2>&1 &)
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
mkdir -p raw9a raw9q
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
MOVES="$@"; [ -z "$MOVES" ] && MOVES="tempo_squat glute_bridge_march pushup wall_sit deep_squat_hold cobra legs_up_wall butterfly clamshell superman"
for m in $MOVES; do
  [ -f b3a_$m.done ] && continue
  [ -f b3ar_$m.done ] || { SKIP=1 RAW=raw9a $PY render_v8.py $m $T13 960 16 light a > log_b3a_$m.txt 2>&1 && echo done > b3ar_$m.done; }
  [ -f b3ar_$m.done ] || continue
  RAW=raw9q $PY render_v8.py $m $T13 400 8 light c > log_b3ac_$m.txt 2>&1
  RAW=raw9q $PY render_v8.py $m 0,0.25,0.5,0.75,1 400 8 light j > log_j_$m.txt 2>&1
  RAWA=raw9a $PY treat_b2.py $m > log_b3at_$m.txt 2>&1 && REDO=1 $PY treat_fade.py $m > log_b3af_$m.txt 2>&1 && echo done > b3a_$m.done
done
echo done > b3a_all.done

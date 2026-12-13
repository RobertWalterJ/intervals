#!/bin/bash
# batch 3C finals: 13 frames per move into raw11a at 960 px / 16 samples (cycle moves: the 24 frames in ts_<move>.txt), resumable with SKIP=1 and .done markers,
# then motion check (c), joint audit (j), normal copy (treat_b2, RAWA=raw11a) and fade copy (treat_fade, which looks in raw11a too).
# Poses: moves11.py. On Windows run_all.ps1 / run_batch.ps1 read this file (raw folders and move list) and run the same steps.
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
mkdir -p raw11a raw11q
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
MOVES="$@"; [ -z "$MOVES" ] && MOVES="seated_tibialis heel_squat atg_split_squat nordic_curl patrick_step heel_walk toe_walk backward_walk skater_hop split_jump"
for m in $MOVES; do
  [ -f b3c_$m.done ] && continue
  TA=$T13; [ -f ts_$m.txt ] && TA=$(cat ts_$m.txt)
  [ -f b3cr_$m.done ] || { SKIP=1 RAW=raw11a $PY render_v8.py $m $TA 960 16 light a > log_b3c_$m.txt 2>&1 && echo done > b3cr_$m.done; }
  [ -f b3cr_$m.done ] || continue
  RAW=raw11q $PY render_v8.py $m $T13 400 8 light c > log_b3cc_$m.txt 2>&1
  RAW=raw11q $PY render_v8.py $m $T13 400 8 light j > log_j_$m.txt 2>&1
  RAWA=raw11a $PY treat_b2.py $m > log_b3ct_$m.txt 2>&1 && REDO=1 $PY treat_fade.py $m > log_b3cf_$m.txt 2>&1 && echo done > b3c_$m.done
done
echo done > b3c_all.done

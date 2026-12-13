#!/bin/bash
# batch 3E finals: 13 frames per move into raw13a at 960 px / 16 samples (cycle moves: the 24 frames in ts_<move>.txt), resumable with SKIP=1 and .done markers,
# then motion check (c), joint audit (j), normal copy (treat_b2, RAWA=raw13a) and fade copy (treat_fade, which looks in raw13a too).
# Poses: moves13.py. On Windows run_all.ps1 / run_batch.ps1 read this file (raw folders and move list) and run the same steps.
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
mkdir -p raw13a raw13q
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
MOVES="$@"; [ -z "$MOVES" ] && MOVES="malasana kneeling_shin cross_body_shoulder soleus_stretch doorway_chest lat_wall supine_hamstring_wall pnf_hamstring sun_salute_a"
for m in $MOVES; do
  [ -f b3e_$m.done ] && continue
  TA=$T13; [ -f ts_$m.txt ] && TA=$(cat ts_$m.txt)
  [ -f b3er_$m.done ] || { SKIP=1 RAW=raw13a $PY render_v8.py $m $TA 960 16 light a > log_b3e_$m.txt 2>&1 && echo done > b3er_$m.done; }
  [ -f b3er_$m.done ] || continue
  RAW=raw13q $PY render_v8.py $m $T13 400 8 light c > log_b3ec_$m.txt 2>&1
  RAW=raw13q $PY render_v8.py $m $T13 400 8 light j > log_j_$m.txt 2>&1
  RAWA=raw13a $PY treat_b2.py $m > log_b3et_$m.txt 2>&1 && REDO=1 $PY treat_fade.py $m > log_b3ef_$m.txt 2>&1 && echo done > b3e_$m.done
done
echo done > b3e_all.done

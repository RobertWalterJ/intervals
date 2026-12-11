#!/bin/bash
# limit-fix re-renders: 13 frames per move into rawfix, then motion check, joint audit, normal and fade copies
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
mkdir -p rawfix
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
while [ ! -f hb3.done ]; do sleep 20; done
pkill -CONT -f "render_v8.py dead_bug"
for m in "$@"; do
  [ -f fix_$m.done ] && continue
  [ -f fixr_$m.done ] || { SKIP=1 RAW=rawfix $PY render_v8.py $m $T13 960 16 light a > log_fix_$m.txt 2>&1 && echo done > fixr_$m.done; }
  [ -f fixr_$m.done ] || continue
  RAW=raw8q $PY render_v8.py $m $T13 400 8 light c > log_fixc_$m.txt 2>&1
  RAW=raw8q $PY render_v8.py $m 0,0.25,0.5,0.75,1 400 8 light j > log_j_$m.txt 2>&1
  $PY treat_fix.py $m > log_fixt_$m.txt 2>&1 && REDO=1 $PY treat_fade.py $m > log_fixf_$m.txt 2>&1 && echo done > fix_$m.done
done
echo done > fix_all.done

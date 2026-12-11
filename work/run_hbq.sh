#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
while [ ! -f audit2.done ]; do sleep 20; done
pkill -STOP -f "render_v8.py dead_bug"
for c in "78 12" "102 12"; do set -- $c; d=raw8q_hb_$1_$2; mkdir -p $d
  BABY='{"tilt":6,"tz":0.14}' BAZ=$1 BEL=$2 RAW=$d $PY render_v8.py happy_baby 0.25,0.75 400 12 light q > log_hbq_$1_$2.txt 2>&1
done
echo done > hbq.done

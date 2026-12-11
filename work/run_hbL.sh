#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
T=$(cat hb_ts.txt)
pkill -STOP -f "render_v8.py dead_bug"
until [ -f hbL.render ]; do SKIP=1 RAW=raw9hbL $PY render_v8.py happy_baby $T 960 16 light a > log_hbL.txt 2>&1 && echo done > hbL.render; sleep 3; done
pkill -CONT -f "render_v8.py dead_bug"
RAWA=raw9hbL $PY treat_b2.py happy_baby > log_hbL_treat.txt 2>&1
REDO=1 $PY treat_fade.py happy_baby > log_hbL_fade.txt 2>&1
RAW=raw8q $PY render_v8.py happy_baby 0,0.25,0.5,0.75 400 8 light j > log_hbL_j.txt 2>&1
echo done > hbL.done

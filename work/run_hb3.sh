#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
T=$(cat hb_ts.txt)
while [ ! -f a8_happy_baby.done ]; do SKIP=1 RAW=raw8a $PY render_v8.py happy_baby $T 1280 32 light a > log_a8_happy_baby.txt 2>&1 && echo done > a8_happy_baby.done; sleep 5; done
$PY treat_b2.py happy_baby > log_b2d_happy_baby.txt 2>&1
RAW=raw8q $PY render_v8.py happy_baby 0,0.25,0.5,0.75 400 8 light j > log_j_happy_baby_v3.txt 2>&1
echo done > hb3.done

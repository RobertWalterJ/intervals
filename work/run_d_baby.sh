#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
T=0,0.05,0.1,0.15,0.2,0.25,0.3,0.35,0.4,0.45,0.5,0.55,0.6,0.65,0.7,0.75,0.8,0.85,0.9,0.95,1
while [ ! -f a8_happy_baby.done ]; do SKIP=1 RAW=raw8a $PY render_v8.py happy_baby $T 1280 32 light a > log_a8_happy_baby.txt 2>&1 && echo done > a8_happy_baby.done; done
$PY treat_b2.py happy_baby > log_b2d_happy_baby.txt 2>&1
RAW=raw8q $PY render_v8.py happy_baby $T 400 8 light c > log_c8_happy_baby.txt 2>&1
echo done > d_baby.done

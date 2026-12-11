#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
while [ ! -f d_baby.done ]; do sleep 20; done
T=$(cat bug_ts.txt)
while [ ! -f a8_dead_bug.done ]; do SKIP=1 RAW=raw8a nice -n 19 $PY render_v8.py dead_bug $T 1280 32 light a > log_a8_dead_bug.txt 2>&1 && echo done > a8_dead_bug.done; sleep 5; done
$PY treat_b2.py dead_bug > log_b2d_dead_bug.txt 2>&1
RAW=raw8q $PY render_v8.py dead_bug $T 400 8 light c > log_c8_dead_bug.txt 2>&1
echo done > d_bug.done

#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
for m in "$@"; do RAW=raw8q nice -n 19 $PY render_v8.py $m 0,0.25,0.5,0.75,1 400 8 light j > log_j_$m.txt 2>&1; echo $m $(tail -1 log_j_$m.txt | cut -c1-150); done

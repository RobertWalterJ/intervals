#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
DBG=dbg_twist.py RAW=raw8q nice -n 19 $PY render_v8.py supine_twist 0,1 400 8 light j > log_dbg_twist.txt 2>&1
DBG=dbg_ipu.py RAW=raw8q nice -n 19 $PY render_v8.py incline_pushup 0,1 400 8 light j > log_dbg_ipu.txt 2>&1
./run_j.sh side_plank half_split plank bird_dog > log_runj3.txt 2>&1
echo done > dbg.done

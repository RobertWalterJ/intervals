#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
while [ ! -f dbg.done ]; do sleep 10; done
RAW=raw8q nice -n 19 $PY render_v8.py supine_twist 0,0.5,1 400 12 light q > log_q8_supine_twist.txt 2>&1
./run_j.sh supine_twist > log_runj4.txt 2>&1
echo done > dbg2.done

#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
export BAZ=108 BEL=15
export BABY='{"rock":2.0,"tx":0.8,"ty":0.52,"tz":0.12,"sx":-0.05,"sy":0.22}'
DBG=dbg_pen.py RAW=raw9hb7 $PY render_v8.py happy_baby 0.243590 960 16 light a > log_hbs10d.txt 2>&1
RAW=raw9hb7 $PY render_v8.py happy_baby 0.243590 960 16 light a > log_hbs10.txt 2>&1
echo done > hbs10.done

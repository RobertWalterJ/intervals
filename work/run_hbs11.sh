#!/bin/bash
cd "$(dirname "$0")"
PY=../../d/work/venv/bin/python
export BAZ=108 BEL=15
export BABY='{"rock":2.0,"tx":0.67,"ty":0.74,"tz":0.05,"sx":-0.03,"sy":0.1}'
DBG=dbg_pen.py RAW=raw9hb8 $PY render_v8.py happy_baby 0.243590 960 16 light a > log_hbs11d.txt 2>&1
RAW=raw9hb8 $PY render_v8.py happy_baby 0.243590 960 16 light a > log_hbs11.txt 2>&1
echo done > hbs11.done

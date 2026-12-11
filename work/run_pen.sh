#!/bin/bash
cd "$(dirname "$0")"
export BAZ=108 BEL=15
export BABY='{"rock":2.0,"tx":0.67,"ty":0.74,"tz":0.05,"sx":-0.03,"sy":0.1}'
DBG=dbg_pen.py RAW=raw9hb8 ../../d/work/venv/bin/python render_v8.py happy_baby 0.243590 960 16 light a > log_pen2.txt 2>&1
echo done > pen2.done

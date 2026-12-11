#!/bin/bash
cd "$(dirname "$0")"
T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
MASKONLY=1 RAW=raw7a ../../d/work/venv/bin/python render_v8.py cat_cow $T13 1280 32 light a > log_ccm.txt 2>&1 && echo done > ccm.done

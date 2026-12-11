#!/bin/bash
cd "$(dirname "$0")"
./run_j.sh supine_twist > log_runj5.txt 2>&1
echo done > dbg3.done

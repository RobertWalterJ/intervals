#!/bin/bash
cd "$(dirname "$0")"
while [ ! -f hbq.done ]; do sleep 20; done
mkdir -p _obsolete/rawfix_twist1; mv rawfix/supine_twist-* _obsolete/rawfix_twist1/; mv fix_supine_twist.done fixr_supine_twist.done fix_all.done _obsolete/rawfix_twist1/
mv hb3.done hb3.keep; echo done > hb3.done
./run_fix.sh supine_twist
python3 audit.py > audit_table.txt 2>&1
echo done > twist2.done

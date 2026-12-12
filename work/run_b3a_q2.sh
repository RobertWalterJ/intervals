#!/bin/bash
cd "$(dirname "$0")"
until [ -f b3a_all.done ]; do sleep 30; done
mv b3a_all.done _obsolete/b3a_all.done.1 2>/dev/null
nice -n 10 ./run_b3a.sh wall_sit glute_bridge_march
echo done > b3a_q2.done

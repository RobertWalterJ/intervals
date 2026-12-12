#!/bin/bash
cd "$(dirname "$0")"
until [ -f b3a_q2.done ]; do sleep 30; done
until [ -f b3a_all.done ]; do sleep 30; done
mv b3a_all.done _obsolete/b3a_all.done.2 2>/dev/null
mv b3a_deep_squat_hold.done _obsolete/b3a_deep_squat_hold.hold 2>/dev/null
mv b3a_butterfly.done _obsolete/b3a_butterfly.hold 2>/dev/null
nice -n 10 ./run_b3a.sh deep_squat_hold butterfly legs_up_wall
echo done > b3a_q3.done

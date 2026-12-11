# Figure clips: handoff (10 Dec 2026, 02:10 UTC)

All paths are under `/tmp/claude-0/-home-user/fed82ecd-de1c-5a6a-8ab0-af64eab7e1b7/scratchpad/design/figures/`.
`W` = `e/work/` (scripts, raw layers, logs). Outputs: `e/app/` (normal) and `e/app_fade/` (white fades with depth).
Python with bpy: `W/../../d/work/venv/bin/python` (run from `W`, written `$PY` below). Plain `python3` for audit.py, jj.py, jv.py.
Do not touch `/home/user/intervals-git`. Never delete: move superseded files into `W/_obsolete/`. No em dashes in any text.

## Pipeline

Render (Cycles CPU, 4 cores, about 32 s per frame alone at 960 px, 16 samples):

    T13=0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
    SKIP=1 RAW=<rawdir> $PY render_v8.py <move> $T13 960 16 light a

Arguments: move, frame times, size, samples, setting, tag. Tags: `a` app layers (mask, ao, claylight per frame),
`q` quick clay draft, `c` motion check (writes `motion_<move>.json`, needed by the fade), `j` joint audit (`joints_<move>.json`).
Env: `SKIP=1` skips frames already on disk (resume), `RAW` output folder, `MASKONLY=1` re-renders only the mask,
`DBG=<script>` runs a script after calibration (no functions or comprehensions that read exec locals; use plain loops),
`BABY='{json}'`, `BAZ`, `BEL` override happy_baby parameters and camera.
Frame files: `<move>-<kind>-aNNN.png`, NNN = round(t*100); cycle moves (`cycle=True`) use round(t*1000).

Raw folders: `raw6a`, `raw7a`, `raw8a` (older, 1280/32), `rawfix` (limit fixes, 960/16). New work: make a new folder, for example `raw9a`.

Treat and encode:

    $PY treat_fix.py <move>            # normal copy from rawfix (sets RAWA=rawfix, calls treat_b2.one)
    RAWA=<rawdir> $PY treat_b2.py <move>   # same for another raw folder (default raw8a); cycle moves go through one_cycle
    REDO=1 $PY treat_fade.py <move>    # fade copy into e/app_fade (needs motion_<move>.json; looks in rawfix, raw8a, raw7a, raw6a in that order)

New moves need entries in `treat_b2.py` (`T.HOLD`, `T.LOOP`), `treat_fade.py` (`M`: class and driving joint) and, for a new raw folder, the list in `treat_fade.rawdir`.
One-shot chain for a 13 frame move: `./run_fix.sh <moves...>` (render, c, j, normal, fade; edit the folder name inside for a new batch).
Joint check: `./run_j.sh <moves>` then `python3 jj.py <move>` (findings only) or `python3 jv.py <move> <joint>...`; full table `python3 audit.py > audit_table.txt`.
Contact sheets: `contact_fix.py` (before and after, reads `fix_notes.json`, `before_fix/`), `contact_d.py` (batch2d), `treat_b1.py contact`, `treat_fade.py strip`.

Where the poses live: `moves3d.py` (split_squat, tibialis_raise, downward_dog, side_plank, pigeon; keyframe style),
`moves7.py` (batch 1: cat_cow, bird_dog, plank, squat_bw, chair_pose, warrior_2, bridge_pose, low_lunge, half_split, sl_calf_raise),
`moves8.py` (batch 2 and the `NEW` table with mus, char, cam, calib). `pose.py` is the rig solver, `studio.py` the scene and muscle regions,
`spring_pass.py` the spring-damper pass (not default; only for flagged moves).

## Standards

- Background exactly the category colour: strength #FF2D8A, knee #A6F20D, yoga #C9A8FF, mobility #25C7FF, stretch #7A3CFF. Category from `research/training/library.json`.
- Figure in four soft OKLCH tone steps of the category hue (`treat_app.py`: top = B-0.20 if B>0.7 else B-0.27, then -0.08, -0.17, -0.26). Worked muscle is the only white (oklch 0.985, 0.01, h). Soft contact shadow. No outlines, no dithering, no second white tone.
- Muscle mapping: `mus` tuple per move in the MOVES tables; regions are defined in `studio.muscle_attr` (quads, glutes, hams, calves, calfwide, tib, delts, obliques, hipout, abs, back, erect, adduct, hamsin, adductm, hamsinm, pecs, uparm, hipflex; `.L` or `.R` limits a side).
- NOWHITE (`treat_b2.py`): seated_breath, savasana. Rest, breathing and passive moves get no white (legs_up_wall will join this set).
- Fade classes (`treat_fade.py`): 1 dynamic stretch (0 below 60% depth, smoothstep to 100%), 1s near-static (70 to 100%), 2 strength (55 to 100%), 3 isometric (constant; if it moves, use 2), 0 none.
- Joint limits: `joint_limits.py` `ROM` table, tolerance 2 degrees, lock = under 5 from straight. Tagged widened rows (`CONTEXT`, applied per move and joint in `MOVE_CTX`): wrist_loaded 95, ankle_loaded 45, foot_top_floor 70, hip_deep_stretch 145, hip_deep_squat 130, hip_back_leg 45, hip_warrior2 55, hip_cross_body 50 (supine_twist top leg only). Clamp every new pose to it and run the `j` audit.
- Forearm rotation is measured from the knuckle line, unfolded to 0..180 (the old palm-normal measure was wrong with the wrist bent back).
- Standing defaults: relaxed finger curls, neutral wrists unless the move loads them, breathing pulse in holds (`p['breath']`), small lagged head motion, soft knees and elbows (5 to 10 degrees) unless the pose needs the lock, lying moves shot so the floor contact reads.
- Render 960 px, 16 samples (approved standard), Lanczos to 640. 86% loop box. mp4 H.264 crf 26, faststart, no audio, yuvj420p full range (`-color_range pc`, bt709). `<id>.webp` 640 peak, `<id>-thumb.webp` 160.
- Checks printed by the treat scripts: `corner_max_diff` within 2 of the category colour, `loop_border_max_diff` 0. Look at the peak, start and mid pngs (`fix_<move>_*.png`, `b2_<move>_*.png`) before reporting.

## Current state

- 25 moves delivered in `e/app` and `e/app_fade`.
- Limit fixes: all 13 done, rendered at 960/16, normal and fade copies written, audit clean (only pose-needed locks remain):
  squat_bw, chair_pose, warrior_1, warrior_2, bridge_pose, sl_glute_bridge, plank, bird_dog, half_split, incline_pushup, side_plank, downward_dog, supine_twist.
  Before files are in `W/before_fix/`. `e/app/limits-fix-contact.jpg` is built (13 moves). I viewed all but the final supine_twist re-render and the sheet itself: view both.
- supine_twist: done. Spine 44, pelvis roll 52, chest roll 8, top hip adduction 43 to 48 (tagged row), knees on the floor. Second render changed only the right arm (elbow bend direction; forearm rotation now 4.5).
- Full audit re-run with the corrected forearm measure: `W/audit_table.txt`, 25 moves, no findings outside "pose needs it".
- happy_baby: `e/app/happy_baby.*` is still v3 (three-quarter view, 75 KB); copies in `W/_obsolete/happy_baby_v3/`. The user rejected that view (looks into the groin).
  Side-view work so far: `moves8.py` BABY now has tilt=6, tz=0.14, camera az 68 el 20, mus `adductm`,`hamsinm` (mid inner thigh regions in studio.py).
  Last draft: `e/app/happy_baby-side-draft.png` (az 68, el 20, peak frame, layers in `W/rawhbs2`). Earlier drafts: `W/rawhbs` (az 78 el 12), `W/rawhbs3` (az 62 el 26).
  Still wrong: the white is a blob near the far knee plus a thin strip, not a band; legs read too straight and too close together (knee 77, was 88; knees need to be wider and shins vertical); elbows only 46 to 49 of flexion; coordinator also saw a blob at the hip in the 01:48 draft. Full loop NOT rendered. az above 90 looks from the HEAD end, below 90 from the feet end (camera at -y is the feet end; head is +y). Happy baby side view is fixed at az 108, el 15.
- dead_bug spring pilot: rendering now at nice 19, 1280/32 (kept so its frames match), 23 of 112 frames in `raw8a`. `run_d_bug.sh` then treats it and writes `d_bug.done`; `run_tail.sh` then makes the fade copies and rebuilds `e/app/batch2d-contact.jpg`.
  Resume after any restart: `cd W && (setsid nohup ./run_d_bug.sh > /dev/null 2>&1 &) && (setsid nohup ./run_tail.sh > /dev/null 2>&1 &)`.
  It roughly doubles the frame time of anything rendering beside it (nice is not honoured well): `pkill -STOP -f "render_v8.py dead_bug"` while other renders run, `-CONT` after.
  To report when done: loop 5.5 s, joint ranges and overshoot from `spring_dead_bug.json`, size against the old 36 KB clip (`_obsolete/dead_bug_v1.mp4`).

## Queue

1. View the final supine_twist (`fix_supine_twist_*.png`) and `e/app/limits-fix-contact.jpg`; send the second report (fix table is in `fix_notes.json`).
2. happy_baby side view: modest framing from the head end, hips down on the mat, knees wide, shins vertical, a white band on the mid inner thigh away from the groin. Send a peak draft frame first, full loop (78 frames, `hb_ts.txt`, 12 fps, 6.5 s) only after it is accepted. Then normal and fade copies. Pelvis float was 3.5 cm in v3.
3. dead_bug spring render (running), then its report and batch2d sheet.
4. Batch 3 at 960/16, limits clamped, standing defaults. No list was given; 49 moves remain:
   strength: tempo_squat, sit_to_stand, step_up, bulgarian_split, glute_bridge_march, sl_rdl, good_morning, bent_knee_calf, wall_sit, clamshell, fire_hydrant, pushup, chair_dip, superman, mountain_climber, squat_jump, skater_hop, split_jump.
   knee: seated_tibialis, heel_walk, toe_walk, atg_split_squat, patrick_step, backward_walk, heel_squat, nordic_curl, couch_stretch, sissy_squat, deep_lunge_hold.
   mobility: open_book, worlds_greatest, hip_9090, ankle_circles, cossack_squat, deep_squat_hold, wall_slide, short_foot.
   stretch: soleus_stretch, butterfly, doorway_chest, cross_body_shoulder, lat_wall, kneeling_shin, supine_hamstring_wall, pnf_hamstring.
   yoga: sun_salute_a, cobra, malasana, legs_up_wall.
   Suggested first ten (reuse existing rigs): tempo_squat, glute_bridge_march, pushup, wall_sit, deep_squat_hold, cobra, legs_up_wall (no white), butterfly, clamshell, superman.

## Gotchas

- A handback or a container restart stops background jobs. Launch with `(setsid nohup ./script.sh > /dev/null 2>&1 &)`, use `SKIP=1` and `.done` marker files, and check `pgrep -af "render_v8|run_"` on resume.
- Foreground commands time out at 120 s unless a longer timeout is passed; wait with `until [ -f x.done ]; do sleep 15; done`.
- Do not wait with `pgrep -f name` inside a `bash -c` string that contains that name: it matches itself and never ends.
- Never put a `#` comment in the middle of a one-line statement in the moves files (it cuts the rest of the line). Run `python3 -c "import ast;ast.parse(open('moves8.py').read())"` after edits; running renders import these files.
- One render at a time. Two Cycles jobs each run at half speed or worse.
- Calibration for supine_twist takes about 10 minutes before the first frame; most moves take 1 to 3.
- `test -nt` against a missing file is true: test for the done file first.
- Planted hands must not move during a loop: change the pole or a constant hand yaw, not per-frame hand targets.
- Elbow or knee under 20 degrees gives no forearm reading (None), which is not a pass by itself: check the bend direction by eye.
- The clock shown by `date` can jump relative to sleeps; trust the done files and logs.

## happy_baby side view (10 Dec 2026)

- Approved: az 108, el 15, hip_deep_stretch tagged for happy_baby (hip flexion 137), knees beside the ribs, shins about 6 deg off vertical, grips touching, white on the far thigh (`adductm.R`, 35 to 80% of the thigh). BABY defaults in moves8.py hold this setup (rock 2.0). Loop raw layers: `raw9hbL`.
- Penetration check `dbg_pen.py` (run with `DBG=dbg_pen.py`) reads about -48 mm between thigh or calf and the torso set on every frame. Accepted as soft-tissue contact (hip crease, buttock, knee against the ribs). Allowed exception for happy_baby.

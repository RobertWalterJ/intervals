# Authoring and rendering the remaining move demos (batches 3C to 3E)

Robert wants the whole set finished. The laptop now does every step for the last 29 moves: poses, previews, its own review, finals, and pushing clips. The cloud session builds the clips into the app.

## The moves

| Batch | Moves |
|---|---|
| 3C | skater_hop, split_jump, seated_tibialis, heel_walk, toe_walk, atg_split_squat, patrick_step, backward_walk, heel_squat, nordic_curl |
| 3D | sissy_squat, deep_lunge_hold, couch_stretch, open_book, worlds_greatest, hip_9090, ankle_circles, cossack_squat, wall_slide, short_foot |
| 3E | soleus_stretch, doorway_chest, cross_body_shoulder, lat_wall, kneeling_shin, supine_hamstring_wall, pnf_hamstring, sun_salute_a, malasana |

The name, cue, mode and category for each id are in `index.html` on `main` (search `"id":"<move>"`). Read each cue; the motion must match it.

## Learn the conventions from batch 3B

Read these first. They are the model to copy:
- `work/batch3b/README.txt`
- `work/moves10.py` (poses, frame tables, the chair, step and bench props, contact calibration, and the airborne `squat_jump` table)
- `work/run_b3b.sh` and `work/prev10.sh`
- The append blocks at the end of `work/joint_limits.py` (MOVE_CTX), `work/treat_b2.py` (HOLD, LOOP, PROP4, NOWHITE) and `work/treat_fade.py` (M, rawdir)

## Steps for each batch

1. **Poses:** put the new moves in a new `work/moves11.py`, then `moves12.py` for 3D and `moves13.py` for 3E. Import each in `render_v8.py` with one try/except line, the same way `moves10` is imported. Don't edit earlier `moves*.py` files or existing moves. Edits to the shared tables are append-only `.update(...)` blocks.
2. **Previews:** 400 px / 8 samples, 5 frames (`0,0.25,0.5,0.75,1`), into `raw11q` (3C), `raw12q` (3D) or `raw13q` (3E). Use the `j` tag for joints and the `c` tag for contacts, as `prev10.sh` does.
3. **Joint check:** `python jj.py <move>` must end with no flags on the 13-frame audit. **Joint limits are a hard rule from Robert.** Fix the pose, never loosen a limit. Add a tagged MOVE_CTX row only where the move genuinely loads a joint, as 3B did for ankle_loaded and wrist_loaded.
4. **Contacts:** feet, hands and knees on the floor or a prop sit 0 to 10 mm above it, never below. Calibrate with the `c` tag.
5. **Self-review:** look at every preview frame. Check that it reads clearly as the move, that the camera shows the action (a side view for most; behind for sideways lifts), and that nothing clips the floor or a prop.
6. **Finals:** add `work/run_b3c.sh` (then `run_b3d.sh`, `run_b3e.sh`), a copy of `run_b3b.sh` with raw folder `raw11a`/`raw12a`/`raw13a`, markers `b3c_`/`b3cr_` (and so on), and the batch's moves. Add the raw folder to `treat_fade.py`'s rawdir.
7. **Clip checks:** `jj` clean, and in the treat log `corner_max_diff` at most 2 and `loop_border_max_diff` 0. Wall moves (`wall_slide`, `lat_wall`, `supine_hamstring_wall`, `doorway_chest`) are the exception: the wall reaches the frame edge, so those two numbers are expected to be high, as they were for `wall_sit` and `legs_up_wall`.
8. **Colour tags:** the mp4 must carry bt709 primaries, transfer and matrix, plus full range. With ffmpeg 9.1 the 3B clips came out missing primaries and transfer. Fix it in the encode (treat_b2 and treat_fade) with `-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range pc`, or remux afterwards with `-c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=1`. Check with ffprobe.
9. **Push:** commit both versions with `git add -f`: `app\<move>.mp4`, `.webp` and `-thumb.webp` into `clips/batch3c/` (then `3d`, `3e`), and the timed-highlight copies from `app_fade\` into `clips/batch3c/fade/`. Commit them plus each batch's 5-frame sheets in `clips/batch3c/sheets/`. Commit the scripts and poses too. Push only to `render-pipeline`, never to `main`.

## Highlight: timed white, icy blue for stretches (Robert's decision)

The app will ship the **timed** copies from `treat_fade.py` (`app_fade\`), not the steady-white ones:
- **Strength (class 2):** white always on, pulsing from 55% to 100% with the load. **Holds (class 3):** constant. **Rest (class 0):** none.
- **Stretches (classes 1 and 1s):** the highlight fades in near full depth and is tinted **icy blue** (`TINTC=(0.92,0.09,255)` in `treat_b2.py`), so stretch reads differently from work. `treat_fade.py` applies the tint automatically to every move whose M class is 1 or 1s.
- Every new move needs a correct M row in `treat_fade.py`: class, driving joint, motion key, component and unit, as the existing rows show. Choose the class from the cue: holding a stretch or mobilising a joint is 1 or 1s; working against load is 2; a static strength hold is 3.
- **Batch 3B:** please push the `app_fade\` copies of the nine 3B moves into `clips/batch3b/fade/`. They are all class 2 or 3, so they need no re-render and no tint.

## Move notes

- **Airborne (skater_hop, split_jump):** clearly leave the floor and land toes first with soft knees, like `squat_jump`. skater_hop is a lateral bound from one leg to the other; film it from the front or slightly above so the sideways travel reads.
- **Walk-in-place (heel_walk, toe_walk, backward_walk):** a seamless step cycle that stays centred in the frame. heel_walk is on the heels with the toes up; toe_walk is high on the balls of the feet.
- **nordic_curl:** kneeling on a pad, heels anchored under a low padded bar prop. The torso lowers forward slowly from upright, hips staying extended (knees to shoulders in a straight line), then returns. Hands ready to catch near the bottom.
- **seated_tibialis:** seated on the 3B chair, heels down, toes lifting.
- **patrick_step:** the 3B step block. One foot on the block; the other heel taps down in front while the knee travels over the toes.
- **heel_squat, atg_split_squat, sissy_squat, cossack_squat, deep_lunge_hold, malasana:** deep knee flexion. Keep heels down where the cue says so, and use an `ankle_loaded` context row only where dorsiflexion genuinely exceeds the default.
- **short_foot:** a small arch lift, seated or standing. Use a close, low camera on the foot so it reads.
- **ankle_circles:** a seated or lying ankle circle that loops seamlessly.
- **sun_salute_a:** a flowing sequence: mountain, arms up, forward fold, half lift, plank, low push-up, cobra or up-dog, down dog, then back to standing. It may need more frames than 13; choose what reads, and keep the loop seamless.
- **Stretches and holds:** hold-style timing (see HOLD in treat_b2). Rest and stretch moves listed in NOWHITE get no white muscle highlight; follow 3B.

## Rules that always apply

- Don't delete files. Move them to `work/_obsolete/`.
- No em dashes in anything user-facing.
- Never commit secrets.
- When a move can't pass `jj` without changing the move itself, note it in the batch README, choose the closest honest version and carry on. Don't stop and wait.

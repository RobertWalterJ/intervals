Batch 3A: 10 moves authored (previews only; finals not run by me).
Edited files: moves9.py (all ten moves, imported in render_v8.py after moves8; backup of render_v8.py in _obsolete/render_v8.py.pre_b3a),
joint_limits.py (MOVE_CTX rows), treat_b2.py (HOLD, LOOP, NOWHITE += legs_up_wall; backup _obsolete/treat_b2.py.pre_b3a),
treat_fade.py (M entries, rawdir looks in raw9a first, zero-division guard; backup _obsolete/treat_fade.py.pre_b3a).
Scripts: run_b3a.sh (finals into raw9a at 960/16), prev9.sh and chain9.sh (previews into raw9q), sheet9.py, zoom9.py.
Frame times for ALL ten (final render, 13 frames; the encoder plays them ping-pong so first and last frame of the loop are identical):
  0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1
Walls: wall_sit and legs_up_wall use a plain opaque panel (7 m x 4 m, 6 cm thick, standing on the floor, face touching the body), not in the framing box,
so it runs past the frame top and sides. Consequence: top corners of those two clips are wall tone, so the corner_max_diff check (2 of category colour) will fail for them by design.

tempo_squat   char kai_v6, cam az 62 el 6, mus quads+glutes. CTX: ankle_loaded, hip_deep_squat. Same squat shape as squat_bw (arms level, stance 0.13); tempo is carried only by HOLD/LOOP timings (6 s). Doubt: looks like squat_bw.
glute_bridge_march  ana, cam 78/10, mus glutes+hams. Trunk tilt 38, shoulders on floor, one knee alternately to the chest (both feet down at e=0.5). No CTX. Fade class 3 (hips held) although legs move; use 2 if preferred.
pushup        kai_v6, cam 62/9, mus pecs+uparm. CTX: wrist_loaded, ankle_loaded. Top: elbows about 15 deg flex, bottom: chest 5 cm off the floor. Doubt: hands near the head at the bottom; I did not check from a second angle.
wall_sit      ana + wall, cam 62/6, mus quads+glutes. Back calibrated so pelvis and shoulder blades reach the wall plane (within 1 mm), head about 6-10 mm in front. Thighs level, shins vertical, hands rest on thighs. No CTX.
deep_squat_hold  ana_bare, cam 30/10, mus adduct+glutes. CTX: ankle_loaded. Knee flexion capped at the 140 limit, so not ass-to-grass. Doubt: prayer hands read wrist extension about 80 (limit 65): audit flag remains.
cobra         ana_bare, cam 72/22, mus erect+back. CTX: wrist_loaded. Starts flat, ends with elbows about 90 flex (low cobra); loop is lift and lower.
legs_up_wall  kai_v6_bare + wall, cam 118/10, NOWHITE. Legs vertical on the wall, feet relaxed. Audit: forearm rotation 82.6 (limit 80, tolerance 2) marginal; I set the hand to a thumb-up resting angle (hs=-3.0 afterwards, previewed 82.6 at -2.5; re-run j).
butterfly     ana_bare, cam 22/20, mus adduct. Doubt: elbow lock flag (3.4 deg at some frames) and wrist deviation about -22 (limit -20). Hands hold the feet.
clamshell     ana, cam -14/28, mus hipout.L. CTX: wrist_loaded (L). Lying on right side, heels together, left knee opens 32 deg. Doubt: head rests without a pillow, bottom arm forward on the floor.
superman      kai_v6, cam 100/30, mus back+erect+glutes. No CTX. Ankles lift 17 cm at peak, chest 15 deg; head partly hidden by the near arm.

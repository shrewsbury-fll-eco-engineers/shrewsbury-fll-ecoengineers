# Robot accuracy changes – Dec 6

This is a summary of the bulk accuracy change on branch `rith1` (commit 07492b6), plus the fixes and tuning after it on Dec 6.

## The short version

Missions behaved differently from run to run for three reasons in the code. We also make small start-position errors that add up as the robot drives:

1. **Settings carried over between missions.** Each mission set its own speeds, and nothing reset them. So a mission behaved differently depending on which mission ran before it. For example, mission 4 started with mission 6's turn settings.
2. **Gyro and distance were not reset.** After the first mission, the next one could start with an old heading.
3. **Wheels kept holding after a mission.** When we moved the robot back into base by hand, the motors fought us, and the next mission started from the wrong spot. Its first move could jerk or turn slightly.
4. **Start position matters a lot.** Missions are long chains of straight and turn moves. Being 1° off at the start puts the robot about 10 mm off after driving 600 mm.

## What we changed in the code

### 1. Every mission starts the same way (`reset_for_mission`)

The menu now calls `r.reset_for_mission()` right before each mission. It:

- puts the drive speeds back to the defaults in `robot.py`
- turns the gyro on and sets heading = 0 (the way the robot faces in base)
- sets driven distance = 0 and both arm angles = 0

Each mission now behaves like it would right after a fresh power-on, whatever ran before it.

### 2. Motors go loose after every mission (`stop_all`)

After a mission ends (normally or with the center button), the menu calls `r.stop_all()`. This lets the wheels and both arms go loose, so we can pick up and place the robot without fighting the motors. Before, this only happened when a mission was stopped with the button.

### 3. Arm speed limit removed (and then restored per mission)

- `robot.py` used to set a hidden 120 deg/s speed limit on both arm motors. So `run_angle(600, …)` or `run_angle(1000, …)` actually ran at 120.
- We removed the limit, so arms run at the speed a mission asks for.
- **What happened:** at the real 600–1000 deg/s the arms swung too hard and threw the robot off. Mission 5 went "wild".
- **Fix:** missions 1, 5 and 6 now have `ARM = 120` at the top and use it for those arm moves. They behave exactly like before. To speed one up, raise `ARM` a little at a time (e.g. 200) and re-test.

### 4. Wall-squaring helper (`square_on_wall`)

We added `r.square_on_wall()`. It backs gently into a wall or mission model until both wheels stop, so the robot ends square to the wall. Then it resets the heading and distance. Use it partway through a mission to remove the error that has built up. No mission uses it yet.

### 5. Cleanup

- Removed `mission_fifteen.py` and `mission_fifteen_part_two.py`, because mission 15 now runs inside mission 6.
- Removed commented-out code and unused imports.
- Removed all color sensor code. The robot has no color sensors, and the hub printed errors at startup when they were set up. The code is still in git history if we add sensors later.

## Mission tuning

- **Mission 7: sped up.** Same distances, turns and arm angles, just faster:
  - approach at 300 mm/s (was 150)
  - arm moves go faster for a shorter time, so they turn the same amount, e.g. `run_time(-20, 1000)` → `run_time(-80, 333)`
  - drives home at 700 mm/s (was 400)
  - team tweaks: `straight(50)` → `65`, `straight(650)` → `670`, a new `turn(-6.7)` before the left arm move
- **Mission 5:** arms back at 120 deg/s. The first arm move (`ram.run_angle(ARM, 120)`) is now turned off (commented out).
- **Mission 1:** arms back at 120 deg/s. Arm lift 120° → 110°, `straight(220)` → `225`, `turn(-25)` → `-35`.
- **Mission 6:** arms back at 120 deg/s, including the fast `run_angle(1000, -130)` move.
- **Mission 4:** no code change, but it now starts with the default settings instead of mission 6's. Check that its ending curve still lands in the right place.

## How to make missions less sensitive to start position

Try these in this order:

1. **Launch jig:** a LEGO L-shaped guide against the base wall, so every start is the same. No code needed.
2. **Wall squaring:** `r.square_on_wall()` where a mission drifts. Start within about 10 cm of the wall.
3. **Exact gyro headings:** `r.face(90)` turns to an exact heading instead of "turn 40 more", so turn errors don't add up.
4. **Slow down only at the end:** fast for most of the drive, slow for the last 30–50 mm before touching a model.
5. **Forgiving attachments:** funnels or wide forks, so being a few mm off still works.

## Still to do

- Run the full match order on the real robot: 7, 6, 4, 1, 5, 3.
- Check mission 4's ending now that it starts with the default settings.
- Try `square_on_wall()` where mission 6 or mission 1 drifts.
- If we want missions 1, 5 or 6 faster, raise `ARM` a little at a time.

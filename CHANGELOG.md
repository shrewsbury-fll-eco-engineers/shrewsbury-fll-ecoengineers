# Changelog

## 2026-12-06

### Fixed
- Attachment motors are no longer capped at 120 deg/s in `robot.py`, so a mission can run an arm faster when it asks for it. Missions 1, 5 and 6 were tuned under the old cap, so each now has `ARM = 120` at the top and uses it for the moves that used to say 300/600/1000: they behave exactly like on `main`. Running them at 600-1000 made the arms swing hard and threw the robot off ("wild" mission 5). Raise `ARM` a little at a time to speed a mission up.
- Every mission now starts in the same state: the menu calls `reset_for_mission()` (default drive settings, gyro heading 0, distance 0) before each mission, so settings no longer carry over from the previous mission.
- Motors now go loose after every mission (`stop_all()`), not only when a mission is stopped with the button. Before, the wheels kept holding their position, so placing the robot by hand made the next mission start from the wrong spot.

### Added
- `square_on_wall()` in `robot.py`: backs gently into a wall until both wheels stop, so the robot is square to it.

### Removed
- `mission_fifteen.py` and `mission_fifteen_part_two.py`: mission 15 now runs inside `mission_six.py`.
- Commented-out code and unused imports in the mission files and `robot.py`.
- All color sensor code (`lcs`/`rcs` setup, `NoOpColorSensor`, line helpers, `color_check.py`): this robot has no color sensors, and the hub printed ENODEV errors at startup when they were configured. Get it back from git history if sensors are added later.

### Why missions were slow and inconsistent
- **Slow:** `robot.py` set `ATTACHMENT_SPEED = 120` as a hard speed limit on both attachment motors (`control.limits(speed=...)`). Any faster speed in a mission was silently cut to 120 deg/s. For example, `r.ram.run_angle(1000, -130)` in mission 6 took over 1 second instead of about 0.13 seconds. `ATTACHMENT_SPEED` is still 120 for the Xbox controller and `recorded_mission.py`, but it is no longer a limit.
- **Settings carried over:** each mission calls `r.robot.settings(...)` and nothing reset them, so a mission behaved differently depending on which mission ran before it. For example, mission 4 started with mission 6's turn settings.
- **Wheels held after a mission:** after a mission finished normally, the drive motors kept holding their last position. Moving the robot by hand into base made the next mission start from the old position and gyro heading, so the first move could jerk or turn slightly.
- **Start position sensitivity:** the missions are chains of `straight()`/`turn()` moves where every small error adds up. A 1 degree error at the start puts the robot about 10 mm off after 600 mm. This is why even 1 mm or a small angle at the start mattered.

### How to make missions less sensitive to the start position
Instead of placing the robot perfectly, line it up again partway through the mission. In order of what to try first:
1. **Launch jig (no code):** a LEGO L-shaped guide that sits against the base wall or line. Kids push the robot into it, so every start is the same. Build one per mission if needed.
2. **Wall squaring:** `r.square_on_wall()` backs gently into a wall or mission model until both wheels stop. This fixes the angle and gives a known distance. Start within about 10 cm of the wall.
3. **Line squaring (needs color sensors, not on this robot):** with two color sensors pointing down at the front, each wheel can stop on a black line so the robot ends square to it. The code was removed on 2026-12-06 because there are no sensors; it is in git history.
4. **Exact gyro headings:** `r.face(90)` turns to an exact heading (0 = the way the robot faced at mission start) instead of "turn 40 more". Turn errors then don't add up.
5. **Slow down only at the end:** drive fast for most of the distance and slowly for the last 30-50 mm before touching a mission model.
6. **Forgiving attachments:** funnels or wide forks, so a few mm off still works.

### Testing notes
- Not yet tested on the real robot. All files compile for the hub, and the full match order (7, 6, 4, 1, 5, 3) and the new helpers were run on a computer with a fake robot.
- **Missions 1, 5 and 6** run their arms at `ARM = 120`, the same as on `main`, so they should behave as before. To make one faster, raise its `ARM` a little at a time (e.g. 200) and re-test.
- **Mission 7 was sped up**: same distances, turns and arm angles, with faster drive speeds and arm moves that keep speed x time the same (e.g. `run_time(-20, 1000)` -> `run_time(-80, 333)`), and a 700 mm/s drive home. If an arm doesn't go far enough, add a little time. Old values are in the comments.
- **Mission 4** used to start with mission 6's turn settings. Now it starts with the defaults, so check that its ending curve still lands in the right place.
- **Next step:** no mission uses the new helpers yet. Try adding `r.square_on_wall()` at a point where mission 6 or 1 drifts.

## 2026-09-28

### Added
- Added Xbox controls for both attachment motors: RB/LB operate the left motor, and X/B operate the right motor.
- Added recording and playback support for both attachment motors.
- Added LT trigger control to run `recorded_mission.py` from the Xbox controller.

### Fixed
- Changed recorded mission execution to use cooperative waits so attachment commands continue running while the mission waits.
- Replaced generated fixed-duration waits with completion checks for the drive base and both attachment motors.
- Added `done()` to the robot motor interface and made absent attachment motors report completion.
- Resolved the Pylance warning on the Pybricks PID getter while preserving the heading-gain adjustment.
- Configured VS Code to discover the project virtual environment using a platform-neutral path; installed the Pybricks development packages in the local environment.
# Changelog

## 2026-12-06

### Fixed
- Attachment motors are no longer capped at 120 deg/s. Speeds in missions like `run_angle(600, ...)` and `run_angle(1000, ...)` now run as written, so missions 5 and 6 are faster. Re-test them: arms move faster than before.
- Every mission now starts in the same state: the menu calls `reset_for_mission()` (default drive settings, gyro heading 0, distance 0) before each mission, so settings no longer carry over from the previous mission.
- Motors now go loose after every mission (`stop_all()`), not only when a mission is stopped with the button. Before, the wheels kept holding their position, so placing the robot by hand made the next mission start from the wrong spot.

### Added
- Line-up helpers in `robot.py`: `square_on_wall()`, `drive_until_line()` and `square_on_line()`.
- Color sensor settings for ports C (left) and D (right). They are commented out in `PORT_MAPPING` until the sensors are mounted (otherwise the hub prints an ENODEV error at startup).
- `color_check.py` to check color sensor left/right wiring and set `BLACK_THRESHOLD`.

### Removed
- `mission_fifteen.py` and `mission_fifteen_part_two.py`: mission 15 now runs inside `mission_six.py`.
- Commented-out code and unused imports in the mission files and `robot.py`.

### Why missions were slow and inconsistent
- **Slow:** `robot.py` set `ATTACHMENT_SPEED = 120` as a hard speed limit on both attachment motors (`control.limits(speed=...)`). Any faster speed in a mission was silently cut to 120 deg/s. For example, `r.ram.run_angle(1000, -130)` in mission 6 took over 1 second instead of about 0.13 seconds. `ATTACHMENT_SPEED` is still 120 for the Xbox controller and `recorded_mission.py`, but it is no longer a limit.
- **Settings carried over:** each mission calls `r.robot.settings(...)` and nothing reset them, so a mission behaved differently depending on which mission ran before it. For example, mission 4 started with mission 6's turn settings.
- **Wheels held after a mission:** after a mission finished normally, the drive motors kept holding their last position. Moving the robot by hand into base made the next mission start from the old position and gyro heading, so the first move could jerk or turn slightly.
- **Start position sensitivity:** the missions are chains of `straight()`/`turn()` moves where every small error adds up. A 1 degree error at the start puts the robot about 10 mm off after 600 mm. This is why even 1 mm or a small angle at the start mattered.

### How to make missions less sensitive to the start position
Instead of placing the robot perfectly, line it up again partway through the mission. In order of what to try first:
1. **Launch jig (no code):** a LEGO L-shaped guide that sits against the base wall or line. Kids push the robot into it, so every start is the same. Build one per mission if needed.
2. **Wall squaring:** `r.square_on_wall()` backs gently into a wall or mission model until both wheels stop. This fixes the angle and gives a known distance. Start within about 10 cm of the wall.
3. **Line squaring with color sensors:** mount two color sensors pointing down at the front, left on port C and right on port D. `r.square_on_line(80)` stops each wheel on a black line, so the robot ends square to it. `r.drive_until_line(200)` drives to the next line.
4. **Exact gyro headings:** `r.face(90)` turns to an exact heading (0 = the way the robot faced at mission start) instead of "turn 40 more". Turn errors then don't add up.
5. **Slow down only at the end:** drive fast for most of the distance and slowly for the last 30-50 mm before touching a mission model.
6. **Forgiving attachments:** funnels or wide forks, so a few mm off still works.

### Testing notes
- Not yet tested on the real robot. All files compile for the hub, and the full match order (7, 6, 4, 1, 5, 3) and the new helpers were run on a computer with a fake robot.
- **Missions 5 and 6 will move their arms much faster** (they ask for 600-1000 deg/s). Mission 1's arm also goes from 120 to 300 deg/s. If an arm overshoots or slams, lower that number. Notes in the code mark these spots. Mission 7 doesn't change: its speeds were already under 120.
- **Mission 4** used to start with mission 6's turn settings. Now it starts with the defaults, so check that its ending curve still lands in the right place.
- **Color sensors:** after mounting them, run `python -m pybricksdev run ble --name lucky-chicken-2 color_check.py`. Put a finger under the left sensor: the LEFT number should drop (if RIGHT drops, swap `lcs` and `rcs` in `PORT_MAPPING`). Then slide over black and white and set `BLACK_THRESHOLD` between them, closer to black.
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
# Changelog

## 2026-12-06

### Fixed
- Attachment motors are no longer capped at 120 deg/s. Speeds in missions like `run_angle(600, ...)` and `run_angle(1000, ...)` now run as written, so missions 5 and 6 are faster. Re-test them: arms move faster than before.
- Every mission now starts in the same state: the menu calls `reset_for_mission()` (default drive settings, gyro heading 0, distance 0) before each mission, so settings no longer carry over from the previous mission.
- Motors now go loose after every mission (`stop_all()`), not only when a mission is stopped with the button. Before, the wheels kept holding their position, so placing the robot by hand made the next mission start from the wrong spot.

### Added
- Line-up helpers in `robot.py`: `square_on_wall()`, `drive_until_line()` and `square_on_line()`.
- Color sensors on ports C (left) and D (right). The robot still runs if they aren't plugged in.
- `color_check.py` to check color sensor left/right wiring and set `BLACK_THRESHOLD`.

### Removed
- `mission_fifteen.py` and `mission_fifteen_part_two.py`: mission 15 now runs inside `mission_six.py`.
- Commented-out code and unused imports in the mission files and `robot.py`.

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
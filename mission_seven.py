################################################################################
# mission_seven.py
#
# Description:
# [Describe What your mission does here]
#
# Author(s): [Your Name(s)]
# Date: [YYYY-MM-DD]
# Version: 1.0
#
# Dependencies:
# - robot
# - pybricks.tools
#
################################################################################
from robot import TURN_RATE, robot

def mission_seven(r: robot):
    print("Running Mission 7")
    # Faster version (2026-12-06): same distances, turns and arm angles as
    # before, just quicker. Each arm move keeps speed x time the same, so
    # it turns the same number of degrees. Old values are in the comments.
    # If an arm doesn't go far enough now, add a little time (e.g. 333 -> 380).

    # Approach: 300 mm/s (was 150). The drive base slows down at the end of
    # every move, so it still arrives gently.
    r.robot.settings(straight_speed=300, straight_acceleration=750, turn_rate=TURN_RATE)
    r.robot.straight(300)

    r.ram.run_time(-80, 333)     # was (-20, 1000): 20 degrees
    r.robot.turn(7.5)
    r.robot.straight(65)
    r.ram.run_time(-80, 333)     # was (-20, 1000): 20 degrees
    r.robot.straight(-150)
    r.ram.run_time(120, 333)     # was (40, 1000): 40 degrees
    r.robot.straight(-150)
    r.robot.turn(-14.85)

    r.robot.settings(straight_speed=400, straight_acceleration=750, turn_rate=TURN_RATE)
    r.robot.straight(670)
    r.robot.turn(-6.7)
    r.lam.run_time(250, 1100)    # was (100, 2750): 275 degrees
    r.robot.straight(-200)
    r.lam.run_time(-250, 400)    # was (-100, 1000): 100 degrees

    # Drive home fast (was 400 mm/s). Stop with the center button in base.
    r.robot.settings(straight_speed=700, straight_acceleration=1000, turn_rate=TURN_RATE)
    r.robot.straight(-10000)

################################
# KEEP THIS AT THE END OF THE FILE
# This redirects to running main.
################################
if __name__ == "__main__":
    from main import main
    main()
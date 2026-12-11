################################################################################
# mission_one.py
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
from robot import robot

ARM = 120  # deg/s for the arm moves below that used to say 300

def mission_one(r: robot):
    print("Running Mission 1")
    # Arm speed: tuned with the arms at 120 deg/s (robot.py used to cap every
    # attachment at 120, so the old 300 values really ran at 120).
    # To speed up, raise ARM a little at a time (e.g. 200) and re-test.
    r.robot.settings(400,800,120,240)
    r.lam.run_angle(ARM, 110)
    r.robot.straight(451)
    r.robot.turn(-10)
    r.robot.straight(225)
    r.robot.turn(-35)

    r.robot.settings(600,1200,120,240)
    r.robot.straight(-30)
    r.robot.turn(43)
    r.robot.straight(-600)

    r.robot.settings(400,800, 120, 240)
    r.robot.turn(-45)
    r.robot.straight(330)
    r.lam.run_angle(ARM, -200)
    r.robot.straight(-350)
    r.robot.turn(-45)
    r.robot.straight(-100)


################################
# KEEP THIS AT THE END OF THE FILE
# This redirects to running main.
################################
if __name__ == "__main__":
    from main import main
    main()
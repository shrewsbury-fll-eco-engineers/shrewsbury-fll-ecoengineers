################################################################################
# mission_six.py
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
from pybricks.tools import wait

ARM = 120  # deg/s for the arm moves below that used to say 300 or 1000

def mission_six(r: robot):
    print("Running Mission 6")
    # Arm speed: tuned with the arms at 120 deg/s (robot.py used to cap every
    # attachment at 120, so the old 300/1000 values really ran at 120).
    # To speed up, raise ARM a little at a time (e.g. 200) and re-test.
    r.robot.settings(500, 1000, 120, 240)
    r.robot.straight(100)
    r.robot.turn(-50)
    r.robot.straight(500)
    # Mission 15 (right side)
    r.ram.run_angle(ARM, -40)
    r.robot.straight(50)
    r.robot.turn(-38)
    r.robot.straight(5)
    r.ram.run_angle(ARM, 80)
    r.robot.straight(10)
    r.robot.straight(-20)
    r.robot.turn(-6)
    r.ram.run_angle(50, -95)
    r.robot.straight(10)
    r.robot.turn(-5)
    wait(1000)
    r.ram.run_angle(50, 30)
    r.robot.straight(-50)
    r.ram.run_angle(ARM, -130)
    # Mission 6
    r.robot.straight(-10)
    r.robot.turn(70)
    r.robot.arc(391, angle=41)
    r.robot.turn(30)
    r.robot.straight(90)
    r.robot.settings(70, 140, 120, 240)
    r.robot.straight(90)
    r.robot.settings(700,1400,120,240)
    r.robot.straight(-50)
    r.robot.turn(-80)
    # Mission #11
    r.robot.straight(-500)
    r.robot.turn(160)
    r.robot.arc(400, angle=60)


################################
# KEEP THIS AT THE END OF THE FILE
# This redirects to running main.
################################
if __name__ == "__main__":
    from main import main
    main()
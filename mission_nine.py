################################################################################
# mission_nine.py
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
from pybricks.tools import wait

def mission_nine(r: robot):
    print("Running Mission 9")
    r.robot.settings(straight_speed=400, turn_rate=TURN_RATE)
    r.robot.straight(267)
    r.ram.run_angle(1500,90)
    r.ram.run_angle(999,-50)
    r.robot.straight(-370)
    wait(10000)

################################
# KEEP THIS AT THE END OF THE FILE
# This redirects to running main.
################################
if __name__ == "__main__":
    from main import main
    main()
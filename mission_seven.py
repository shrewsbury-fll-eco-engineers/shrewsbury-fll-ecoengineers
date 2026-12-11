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
    r.robot.settings(straight_speed=150, turn_rate=TURN_RATE)
    r.robot.straight(350)

    r.robot.turn(8.5)
    r.robot.straight(80)
    r.ram.run_time(-55,1000)
    r.robot.straight(-150)
    r.ram.run_time(40,1000)
    r.robot.straight(-50)
    r.robot.turn(-10)

    r.ram.run_time(-130,1000)
    r.lam.run_time(-130,1000)

    r.robot.straight(250)
    r.robot.turn(20)
    r.lam.run_time(40,1000)
    r.robot.straight(-150)
    r.robot.turn(-22)
    r.lam.run_time(100,1000)
    r.robot.straight(426)
    r.robot.turn(-20)
    r.robot.settings(straight_speed=100, turn_rate=TURN_RATE)
    r.robot.straight(-200)
################################
# KEEP THIS AT THE END OF THE FILE
# This redirects to running main.
################################
if __name__ == "__main__":
    from main import main
    main()
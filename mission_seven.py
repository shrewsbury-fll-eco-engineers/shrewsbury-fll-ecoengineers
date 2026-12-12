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
    r.robot.settings(straight_speed=400, turn_rate=TURN_RATE)
    r.robot.straight(350)
    r.robot.reset(0,0)

    r.robot.turn(8.5)
    r.robot.straight(80)
    r.ram.run_time(-55,1000)
    r.robot.straight(-150)
    r.ram.run_time(40,1000)
    r.robot.straight(-50)
    r.robot.turn(-10)

    r.robot.reset(0,0)

    r.ram.run_time(-130,1000, wait=False)
    r.lam.run_time(-130,1000, wait=False)

    r.robot.straight(215)
    r.robot.turn(20)
    r.lam.run_angle(999, 35)
    r.robot.straight(-150)
    r.robot.turn(-21)
    r.lam.run_angle(999, -100)
    r.robot.straight(260)
    r.lam.run_angle(60, 60)
    r.robot.straight(70)
    r.robot.straight(-70)
    r.lam.run_angle(999, -100)
    r.lam.run_angle(999, 100)
    r.robot.reset(0,0)
    r.robot.straight(-600)
    
################################
# KEEP THIS AT THE END OF THE FILE
# This redirects to running main.
################################
if __name__ == "__main__":
    from main import main
    main()
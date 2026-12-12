################################################################################
# mission_five.py
#
# Description: Reaching Roots mission (Optimized)
# Author(s): [Your Name(s)]
# Date: 2026-10-17
# Version: 2.0
#
# Dependencies:
# - robot
# - pybricks.tools
################################################################################

from robot import robot
from pybricks.tools import wait
from pybricks.parameters import Stop


def mission_five(r: robot):
    print("Running Reaching Roots Mission (Fast)")

    # Initialize gyro and snappy drive settings
    r.robot.use_gyro(True)
    r.robot.settings(straight_speed=600, straight_acceleration=1200, turn_rate=200, turn_acceleration=400)

    # Initial mechanism action and approach
    r.ram.run_angle(1000, 120)
    r.robot.straight(750)
    r.robot.reset(0, 0)


    # Adjust settings for precision section
    r.robot.settings(straight_speed=400, straight_acceleration=800, turn_rate=150, turn_acceleration=300)

    # Boosted motor speed from 40 to 600
    r.ram.run_angle(600, -70)
    r.lam.run_angle(600, -100)
    r.robot.straight(128)
    r.lam.run_angle(600, 90)
    r.robot.turn(-25)
    r.robot.straight(-128)

    r.robot.reset(0, 0)
    r.robot.turn(15)
    r.robot.straight(-45)

    r.ram.run_angle(600, 70)
    r.robot.straight(28)
    r.ram.run_angle(600, -90)
    r.robot.straight(185)
    r.robot.turn(-20)

    # Maximize speed for return travel
    r.robot.settings(straight_speed=700, straight_acceleration=1400, turn_rate=220, turn_acceleration=440)

    # Old return path (stop-and-turn), kept for reference:
    # r.robot.straight(-200)
    # r.robot.turn(5)
    # r.robot.straight(-73)
    # r.robot.turn(38)
    # r.robot.straight(-1000)

    # New return path: one smooth backward arc that ends at the same spot
    # and heading as above. then=Stop.NONE means the robot flows straight
    # into the next move without stopping in between.
    # If the robot curves the wrong way, change -150 to 150.
    r.robot.straight(-207, then=Stop.NONE)
    r.robot.arc(-150, angle=-48, then=Stop.NONE)
    r.robot.straight(-950)
    wait(10000)


################################
# KEEP THIS AT THE END OF THE FILE
# This redirects to running main.
################################
if __name__ == "__main__":
    from main import main
    main()
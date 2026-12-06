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


def mission_five(r: robot):
    print("Running Reaching Roots Mission (Fast)")

    # Snappy drive settings
    r.robot.settings(straight_speed=600, straight_acceleration=1200, turn_rate=200, turn_acceleration=400)
    
    # NOTE: attachments now really run at the speeds below (they were all
    # capped at 120 deg/s before 2026-12-06). Lower them if an arm overshoots.
    # Initial mechanism action and approach
    r.ram.run_angle(1000, 120)
    r.robot.straight(750)
    r.robot.reset(0, 0)
    
    
    # Adjust settings for precision section
    r.robot.settings(straight_speed=400, straight_acceleration=800, turn_rate=150, turn_acceleration=300)
    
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
    
    r.robot.straight(-200)
    r.robot.turn(5)
    r.robot.straight(-73)
    r.robot.turn(35)
    r.robot.straight(-1000)

################################
# KEEP THIS AT THE END OF THE FILE
# This redirects to running main.
################################
if __name__ == "__main__":
    from main import main
    main()
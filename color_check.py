################################################################################
# color_check.py
#
# Checks the two color sensors before using drive_until_line() or
# square_on_line(). Prints both sensors' reflection twice a second.
#
# WHAT TO CHECK:
#   1. Left/right: put a finger under the LEFT sensor. The LEFT number
#      should drop. If the RIGHT one drops instead, swap "lcs" and "rcs"
#      in PORT_MAPPING in robot.py.
#   2. Threshold: slide the robot over a black line and over white mat.
#      Write down both numbers. Set BLACK_THRESHOLD in robot.py between
#      them, closer to black (e.g. black 8, white 90 -> 20).
#
# Press the center button to stop.
#
# HOW TO RUN (from the project folder, with the .venv active):
#   python -m pybricksdev run ble --name lucky-chicken-2 color_check.py
#
# Author: ECO Engineers
# Date: 2026-12-06
################################################################################

from robot import robot, BLACK_THRESHOLD, NoOpColorSensor
from pybricks.tools import wait


def color_check(r: robot):
    if isinstance(r.lcs, NoOpColorSensor):
        print("LEFT color sensor not found: check the cable and PORT_MAPPING")
    if isinstance(r.rcs, NoOpColorSensor):
        print("RIGHT color sensor not found: check the cable and PORT_MAPPING")
    print("Threshold is", BLACK_THRESHOLD, "(below = black)")
    lowest = [100, 100]
    highest = [0, 0]
    while True:
        values = [r.lcs.reflection(), r.rcs.reflection()]
        for i in range(2):
            lowest[i] = min(lowest[i], values[i])
            highest[i] = max(highest[i], values[i])
        print(
            "LEFT {:3d} {:5}   RIGHT {:3d} {:5}   (left min/max {}/{}, right min/max {}/{})".format(
                values[0], "BLACK" if values[0] < BLACK_THRESHOLD else "",
                values[1], "BLACK" if values[1] < BLACK_THRESHOLD else "",
                lowest[0], highest[0], lowest[1], highest[1],
            )
        )
        wait(500)


if __name__ == "__main__":
    color_check(robot())

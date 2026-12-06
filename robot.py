################################################################################
# robot.py
#
# Defines the Robot class for SPIKE Prime, handling motor and sensor initialization,
# drive base configuration, and additional utility functions. This module also 
# centralizes all necessary imports so that mission files can use robot features 
# without redundant imports.
#
# Author: ECO Engineers
# Initial Date: 2025-03-15
# Last Modified: 2026-12-06
# Version: 1.3
#
# Calibration: values below were verified live on lucky-chicken-2.
# See docs/pybricks_setup_for_vscode.md section 14 before changing them.
#
# Dependencies:
# - pybricks.pupdevices (Motor, ColorSensor)
# - pybricks.parameters (Port, Direction, Axis, Side, Stop, Color, Button, Icon)
# - pybricks.robotics (DriveBase)
# - pybricks.hubs (PrimeHub)
# - pybricks.tools (wait, StopWatch)
#
# Configuration:
# - Defines port mappings for motors and sensors
# - Sets up robot dimensions, motor directions, and display orientation
# - Provides battery level indication and other helper functions
#
# Type Checking:
# - Protocol-based typing is available to Pyright/Pylance for full IntelliSense
# - All typing constructs are guarded behind TYPE_CHECKING so they never
#   execute on MicroPython at runtime
#
################################################################################

# --- Pybricks imports (available at runtime on the hub) ---
from pybricks.pupdevices import Motor, ColorSensor
from pybricks.parameters import (
    Port,
    Direction,
    Axis,
    Side,
    Stop,
    Color,
    Button,
    Icon,
)
from pybricks.robotics import DriveBase
from pybricks.hubs import PrimeHub
from pybricks.tools import wait, StopWatch

# --- Typing (only evaluated by Pyright/Pylance, never on MicroPython) ---
try:
    from typing import TYPE_CHECKING
except ImportError:
    TYPE_CHECKING = False

if TYPE_CHECKING:
    from typing import Any, Optional
    from typing_extensions import Final, Protocol

    class MotorControlLike(Protocol):
        """Structural type matching the motor control API."""

        def limits(self, *args: Any, **kwargs: Any) -> None: ...

    class MotorLike(Protocol):
        """Structural type matching both Motor and NoOpMotor."""

        @property
        def control(self) -> MotorControlLike: ...

        def reset_angle(self, angle: int) -> None: ...

        def run(self, speed: int) -> None: ...

        def run_time(
            self,
            speed: int,
            time: int,
            then: Stop = Stop.HOLD,
            wait: bool = True,
        ) -> None: ...

        def run_angle(
            self,
            speed: int,
            rotation_angle: int,
            then: Stop = Stop.HOLD,
            wait: bool = True,
        ) -> None: ...

        def run_until_stalled(
            self,
            speed: int,
            then: Stop = Stop.COAST,
            duty_limit: Optional[int] = None,
        ) -> int: ...

        def dc(self, duty: int) -> None: ...

        def stop(self) -> None: ...

        def done(self) -> bool: ...

    class ColorSensorLike(Protocol):
        """Structural type matching both ColorSensor and NoOpColorSensor."""

        def reflection(self) -> int: ...
        def ambient(self) -> int: ...
else:
    # Runtime fallbacks so annotation names exist on MicroPython.
    # Function-body annotations (self.x: T) are NOT evaluated in
    # CPython ≥3.0 or MicroPython, but module/class-level references
    # would be — these empty classes keep both cases safe.
    class MotorLike:  # type: ignore[no-redef]
        pass

    class ColorSensorLike:  # type: ignore[no-redef]
        pass


################################################################################
#### <--------------------- BEGIN ROBOT CONFIGURATION --------------------> ####
################################################################################

#############################################
# ROBOT DIAGRAM
############################################# 
# The base robot is required to have: 
#   2 drive motors
# The base robot may optionally have:
#   0-2 attachment motors
#   0-2 color sensors
#
# These are labelled in the diagram below. Your robot doesn't need 
# to follow this exact layout.  The goal is more to identify the drive and
# attachment motors and indicate whether they are on the left side or the right
# side of your robot.
#  When present on your robot, the following definitions are used:
# "LCS"  Left Color Sensor
# "RCS"  Right Color Sensor
# "LAM"  Left Attachment Motor
# "RAM"  Right Attachment Motor
# "LDM"  Left Drive Motor
# "RDM"  Right Drive Motor
#
#                   FRONT
#        ___________________________
# LEFT  |                           |   RIGHT
# SIDE  |                           |   SIDE
#       |   [ LCS ]       [ RCS ]   |   <-- Left and Right Color Sensors
#       |                           |
#       |   [ LAM ]       [ RAM ]   |   <-- Left and Right Attachment Motors
#   -   |                           |   -
#  | |  |___________________________|  | |
#  | |  |                           |  | |
#  | |==|===[ LDM ]       [ RDM ]===|==| |   <-- Left and Right Drive Motors
#  | |  |___________________________|  | |
#  | |                                 | |
#   -               BACK                -
#
#    <---------AXLE_TRACK (mm)--------->
#
#
#############################################
# Define Robot Parameters Here
#############################################
# Configuration parameters used by DriveBase.  
# Methods which use these parameters include:
#   r.robot.turn()
#   r.robot.straight()
#   r.robot.arc()
#   r.robot.drive()
TIRE_DIAMETER: int = 56  # mm
AXLE_TRACK: int = 113  # mm; gyro-calibrated on lucky-chicken-2 (was 130, over-rotated turns ~15%)
STRAIGHT_SPEED: int = 300  # mm/sec
STRAIGHT_ACCEL: int = 500  # mm/sec^2 — gentler start/stop reduces ball-caster push drift (tested on lucky-chicken-2)
# Gyro calibration per hub: degrees the gyro reports for one REAL full turn.
# Each hub's gyro is slightly different. Measure by spinning 5 full turns
# and checking how far short/past the start line the robot stops.
# lucky-chicken-2 read ~0.8% high (5 gyro turns fell ~15 deg short).
HEADING_CORRECTIONS: dict = {
    "lucky-chicken-2": 363.7,
}
HEADING_KP_MULTIPLIER: float = 8.0  # strong gyro heading hold; 8x gave least drift and least oscillation (lucky-chicken-2)
TURN_RATE: int = 45  # deg/sec
TURN_ACCEL: int = 1000  # deg/sec^2 — same platform cap as STRAIGHT_ACCEL
# Attachment speed used by recorded_mission.py and the Xbox controller.
# This is NOT a speed limit: missions can run attachments faster, e.g.
# r.ram.run_angle(600, 90) really runs at 600 deg/sec.
ATTACHMENT_SPEED: int = 120  # deg/sec

#############################################
# Color Sensor Settings
#############################################
# Reflection is 0 (dark) to 100 (bright). On the FLL mat, black lines read
# about 5-15 and white about 80-100. Run color_check.py to measure your
# own sensors, then set BLACK_THRESHOLD between black and white
# (closer to black).
BLACK_THRESHOLD: int = 20

#############################################
# Define Robot Port Mappings
#############################################
# This needs to be setup according to how you
# wired your robot.  If you don't have color sensor(s) or
# attachment motor(s) you can comment them out.
PORT_MAPPING: dict[str, Port] = {
    "ldm": Port.B,  # Left Drive Motor (Required)  — verified physical left on lucky-chicken-2
    "rdm": Port.F,  # Right Drive Motor (Required) — verified physical right on lucky-chicken-2
    "lam": Port.A,  # Left Attachment Motor  — verified on lucky-chicken-2
    "ram": Port.E,  # Right Attachment Motor — verified on lucky-chicken-2
    # Color sensors: NOT mounted on lucky-chicken-2 yet, so they are off.
    # After mounting them on ports C and D, remove the # from both lines
    # and check left/right with color_check.py. Until then, the line
    # helpers just drive max_distance and report "no line found".
    #"lcs": Port.C,  # Left Color Sensor
    #"rcs": Port.D,  # Right Color Sensor
}


#############################################
# Define Brain Orientation
#############################################
# Indicate which side of the brain faces the front of the robot.
#  
#
#               FRONT
#            
#          ------<->------
#         |      USB      |
#         | A           B |
#         |               |
#   LEFT  | C           D |  RIGHT
#         |               |
#         | E           F |
#         |               |
#         |     <-()->    |             
#          ---------------
#               BOTTOM
DISPLAY_ORIENTATION: Side = Side.TOP

#############################################
# Define Forward (Positive) Rotation For Each Motor
#############################################
# Define whether each motor's "forward" spinning direction
# is clockwise or counter-clockwise.  This is likely to be
# needed when drive or attachment motors are installed inverted
# or upside down.  If your attachment motor is spinning in the wrong
# direction or if your robot spins in circles when you are trying to
# drive straight, you likely need to change one of these settings.
LDM_POSITIVE_DIRECTION: Direction = Direction.COUNTERCLOCKWISE
# RDM is mirror-mounted on the opposite side of the robot, so its
# positive (forward) sense is the opposite rotation from the LDM.
# Both set to the same direction makes the wheels fight each other and
# the robot spins in place instead of driving straight.
RDM_POSITIVE_DIRECTION: Direction = Direction.CLOCKWISE
LAM_POSITIVE_DIRECTION: Direction = Direction.CLOCKWISE
RAM_POSITIVE_DIRECTION: Direction = Direction.CLOCKWISE

################################################################################
#### <--------------------- END ROBOT CONFIGURATION ----------------------> ####
################################################################################


# -----------------------------
# NoOp stand-ins for missing hardware
# -----------------------------
# These are plain classes (no Protocol inheritance) so they work on MicroPython.
# Pyright checks structural compatibility against MotorLike / ColorSensorLike
# automatically because Protocols use structural subtyping.

class NoOpMotorControl:
    """Motor control stand-in used by the NoOpMotor type stub."""

    def limits(self, *, speed=None, acceleration=None, torque=None):
        return None


class NoOpMotor:
    """Motor-shaped object that silently does nothing when hardware is absent."""

    def __init__(self):
        self.control = NoOpMotorControl()

    def reset_angle(self, angle):
        return None

    def run(self, speed):
        return None

    def run_time(self, speed, time, then=Stop.HOLD, wait=True):
        return None

    def run_angle(self, speed, rotation_angle, then=Stop.HOLD, wait=True):
        return None

    def run_until_stalled(self, speed, then=Stop.COAST, duty_limit=None):
        return 0

    def dc(self, duty):
        return None

    def stop(self):
        return None

    def done(self):
        return True


class NoOpColorSensor:
    """ColorSensor-shaped object that returns safe defaults when not installed."""

    def reflection(self):
        return 50

    def ambient(self):
        return 0


################################
# Define Robot Class
################################
# The Robot class describes your robot including which motors and sensors
# are present.  You may also choose to add custom methods like line following,
# a wheel cleaning routine, gyro calibration, etc. 
class robot:
    def __init__(self, port_mapping=PORT_MAPPING):
        """
        SPIKE Prime robot wrapper.

        Design goal for kid-friendly mission editing:
        - No attribute should be Optional/None in common usage.
        - Missing attachments/sensors become NoOp objects instead of None,
          so VS Code doesn't show "attribute of None" squiggles.
        """
        self.port_mapping = port_mapping
        self.display_orientation = DISPLAY_ORIENTATION
        
        try:
            # Axis negation is valid in Pybricks but rejected by type stubs
            self.hub = PrimeHub(top_side=Axis.Z, front_side=-Axis.Y)  # pyright: ignore
            self.hub.display.orientation(self.display_orientation)
            self.hub.speaker.volume(50)
            # Apply this hub's gyro calibration (saved on the hub too, but
            # re-applying keeps it correct after firmware updates/resets).
            correction = HEADING_CORRECTIONS.get(self.hub.system.name())
            if correction and self.hub.imu.settings()[-1] != correction:
                self.hub.imu.settings(heading_correction=correction)
        except Exception as e:
            print("Hub initialization error", e)
            raise

        # Ensure drive motors are defined, else fail
        if "ldm" not in self.port_mapping or "rdm" not in self.port_mapping:
            raise ValueError("Left and Right Drive Motors must be defined!")
        
        try:
            self.ldm = Motor(
                self.port_mapping["ldm"],
                positive_direction=LDM_POSITIVE_DIRECTION,
            )
        except Exception as e:
            print("Left drive motor initialization error", e)
            raise
        
        try:
            self.rdm = Motor(
                self.port_mapping["rdm"],
                positive_direction=RDM_POSITIVE_DIRECTION,
            )
        except Exception as e:
            print("Right drive motor initialization error", e)
            raise
        
        try:
            self.robot = DriveBase(
                self.ldm, self.rdm, TIRE_DIAMETER, AXLE_TRACK,
            )
            # Gyro holds heading (verified: <1 deg drift per 300 mm on lucky-chicken-2).
            # Keep the robot still for ~1 s at startup so the gyro can calibrate.
            self.robot.use_gyro(True)
            self.robot.settings(
                STRAIGHT_SPEED, STRAIGHT_ACCEL,
                TURN_RATE, TURN_ACCEL,
            )
            # Strengthen heading correction (keeps ki/kd at Pybricks defaults).
            kp, ki, kd, _, _ = self.robot.heading_control.pid()  # type: ignore[reportGeneralTypeIssues]
            self.robot.heading_control.pid(
                int(kp * HEADING_KP_MULTIPLIER), ki, kd
            )
            self.robot.reset()
        except Exception as e:
            print("Drive base initialization error", e)
    
        # --- Attachment motors (real or NoOp) ---
        self.lam: MotorLike = NoOpMotor()
        if "lam" in self.port_mapping:
            try:
                self.lam = Motor(
                    self.port_mapping["lam"],
                    positive_direction=LAM_POSITIVE_DIRECTION,
                )
            except Exception as e:
                print("Left attachment motor initialization error:", e)
        
        self.ram: MotorLike = NoOpMotor()
        if "ram" in self.port_mapping:
            try:
                self.ram = Motor(
                    self.port_mapping["ram"],
                    positive_direction=RAM_POSITIVE_DIRECTION,
                )
            except Exception as e:
                print("Right attachment motor initialization error", e)
        
        # --- Color sensors (real or NoOp) ---
        self.lcs: ColorSensorLike = NoOpColorSensor()
        if "lcs" in self.port_mapping:
            try:
                self.lcs = ColorSensor(self.port_mapping["lcs"])
            except Exception as e:
                print("Left color sensor initialization error", e)
        
        self.rcs: ColorSensorLike = NoOpColorSensor()
        if "rcs" in self.port_mapping:
            try:
                self.rcs = ColorSensor(self.port_mapping["rcs"])
            except Exception as e:
                print("Right color sensor initialization error", e)

    #####################################
    # Custom Methods
    #####################################

    def drive_straight(self, speed):
        """Drive forward or backward while holding the current heading."""
        if speed == 0:
            self.robot.stop()
            return

        # Do NOT call self.robot.reset() here. With gyro driving on, reset()
        # zeroes the drive base angle while the gyro still reads the last
        # turn, so the robot swings back to its pre-turn heading (measured:
        # -46 deg while backing up after a 45 deg turn). drive() already
        # holds the heading the robot has right now.
        self.robot.drive(speed, 0)

    def face(self, target):
        """Turn in place until the gyro reads the target heading (degrees).

        Used by recorded missions: face(start + 52.3) turns to 52.3 degrees
        from the heading the mission started at.
        """
        error = target - self.hub.imu.heading()
        if abs(error) >= 0.5:
            self.robot.reset(0, self.hub.imu.heading())
            self.robot.turn(error)
        # Hold this heading on the next straight.
        self.robot.reset(0, self.hub.imu.heading())

    def brake_drive(self):
        """Stop driving by braking (quicker, crisper stop than stop_drive)."""
        self.robot.brake()

    def stop_drive(self):
        """Stop driving and require a new heading reference next time."""
        self.robot.stop()

    def drive_turn(self, rate):
        """Turn in place and require a new heading reference afterward."""
        self.robot.drive(0, rate)

    #####################################
    # Mission start / end
    #####################################

    def reset_for_mission(self):
        """Put the robot in the same known state before every mission.

        The menu calls this right before each mission, so every mission
        starts exactly like it would after a fresh power-on:
        - drive settings back to the defaults at the top of this file
        - gyro on, heading = 0 (the way the robot faces in base)
        - driven distance = 0, attachment angles = 0
        Missions that want other speeds call r.robot.settings(...) themselves.
        """
        # reset() also stops the drive base and sets the gyro heading to 0.
        self.robot.use_gyro(True)
        self.robot.reset(0, 0)
        self.robot.settings(
            STRAIGHT_SPEED, STRAIGHT_ACCEL,
            TURN_RATE, TURN_ACCEL,
        )
        self.lam.reset_angle(0)
        self.ram.reset_angle(0)

    def stop_all(self):
        """Let every motor go loose so the robot can be picked up and placed.

        The menu calls this after every mission. If the motors kept holding
        their last position, moving the robot by hand would make the next
        mission start from the wrong spot.
        """
        self.robot.stop()
        self.lam.stop()
        self.ram.stop()

    #####################################
    # Re-aligning during a mission
    #####################################
    # Small start-position errors grow the farther the robot drives.
    # These helpers fix them in the middle of a mission by lining up
    # against something on the field.

    def _mm_to_deg(self, mm_per_s):
        """Convert a drive speed in mm/s to wheel speed in deg/s."""
        return int(mm_per_s * 360 / (3.14159 * TIRE_DIAMETER))

    def square_on_wall(self, backward=True, power=40, max_time=1500, heading=0):
        """Push gently into a wall until both wheels stop, so the robot is square to it.

        Start within about 10 cm of the wall. When it's done, the gyro
        heading is set to `heading` and the driven distance to 0.

        Arguments:
            backward: True to back into the wall, False to drive forward into it.
            power: how hard to push, 0-100. Keep it low (30-50).
            max_time: give up after this many ms if no wall is found.
            heading: the heading the robot faces once squared on this wall.

        Example:
            r.square_on_wall()                # back into the wall behind
            r.robot.straight(400)             # distance now measured from the wall
        """
        duty = -power if backward else power
        self.robot.stop()
        self.ldm.dc(duty)
        self.rdm.dc(duty)
        watch = StopWatch()
        wait(300)  # let the wheels get moving before checking for a stop
        while watch.time() < max_time:
            if abs(self.ldm.speed()) < 30 and abs(self.rdm.speed()) < 30:
                break
            wait(10)
        wait(200)  # keep pushing a moment so both wheels sit flat
        self.robot.reset(0, heading)

    def drive_until_line(self, speed=150, max_distance=600, threshold=BLACK_THRESHOLD):
        """Drive straight until either color sensor sees a black line.

        Use a negative speed to drive backward. Stops after max_distance mm
        if no line is found.

        Returns:
            True if a line was found, False if it gave up.

        Example:
            r.drive_until_line(200)           # drive to the next black line
            r.robot.straight(60)              # then a short, exact move
        """
        start = self.robot.distance()
        self.robot.drive(speed, 0)
        found = False
        while abs(self.robot.distance() - start) < max_distance:
            if self.lcs.reflection() < threshold or self.rcs.reflection() < threshold:
                found = True
                break
            wait(5)
        self.robot.brake()
        if not found:
            print("drive_until_line: no line found within", max_distance, "mm")
        return found

    def square_on_line(self, speed=80, max_distance=300, threshold=BLACK_THRESHOLD, heading=None):
        """Drive to a black line and stop each wheel on it, so the robot is square to the line.

        Each wheel stops when the color sensor on its side sees black.
        Needs both color sensors (left on lcs, right on rcs). Go slowly:
        speed 50-100 mm/s works best.

        Arguments:
            speed: mm/s; negative to back onto a line.
            max_distance: give up after this many mm.
            threshold: reflection below this counts as black.
            heading: if given, the gyro is set to this heading once squared.

        Returns:
            True if both sensors found the line, False if it gave up.
        """
        self.robot.stop()
        wheel_speed = self._mm_to_deg(speed)
        max_deg = self._mm_to_deg(max_distance)
        left_start = self.ldm.angle()
        right_start = self.rdm.angle()
        self.ldm.run(wheel_speed)
        self.rdm.run(wheel_speed)
        left_done = False
        right_done = False
        while not (left_done and right_done):
            if not left_done and self.lcs.reflection() < threshold:
                self.ldm.hold()
                left_done = True
            if not right_done and self.rcs.reflection() < threshold:
                self.rdm.hold()
                right_done = True
            if (abs(self.ldm.angle() - left_start) > max_deg
                    or abs(self.rdm.angle() - right_start) > max_deg):
                self.ldm.hold()
                self.rdm.hold()
                print("square_on_line: line not found within", max_distance, "mm")
                break
            wait(5)
        found = left_done and right_done
        # Make the drive base start fresh from where the wheels are now.
        if heading is None:
            self.robot.reset(0, self.hub.imu.heading())
        else:
            self.robot.reset(0, heading)
        return found

    def show_battery_level(self):
        """Display battery level using LED ring and matrix."""
        self.hub.display.off()
        current_voltage = self.hub.battery.voltage()
        print(f"Battery Voltage: {current_voltage} mV")

        voltage_levels = [6000, 6400, 6800, 7200, 8300]
        led_colors = [Color.RED, Color.RED, Color.ORANGE, Color.GREEN, Color.BLUE]

        for i, threshold in enumerate(voltage_levels):
            if current_voltage < threshold:
                led_color = led_colors[i]
                break
        else:
            led_color = Color.BLUE

        self.hub.light.on(led_color)

        battery_icon = [
            [0, 0, 100, 0, 0],
            [0, 100, 100, 100, 0],
            [0, 100, 100, 100, 0],
            [0, 100, 100, 100, 0],
            [0, 100, 100, 100, 0],
        ]
        off_icon = [[0] * 5 for _ in range(5)]

        if led_color in [Color.ORANGE, Color.RED]:
            for _ in range(5):
                self.hub.display.icon(battery_icon)  # pyright: ignore[reportArgumentType]
                wait(500)
                self.hub.display.icon(off_icon)  # pyright: ignore[reportArgumentType]
                wait(500)


################################
# KEEP THIS AT THE END OF THE FILE
# This redirects to running main.
################################
if __name__ == "__main__":
    from main import main
    main()

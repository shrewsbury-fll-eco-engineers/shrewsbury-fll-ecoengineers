# MSP430G2231 BME280 temperature indicator

This CCS C program turns the LaunchPad red LED on when the BME280 temperature
is above 15.00 C. At or below 15.00 C, it turns on a green LED connected to
P1.4. Sensor or I2C errors leave the red LED on.

## Hardware assumptions

- MSP430 LaunchPad with an MSP430G2231.
- BME280 is connected by I2C at address `0x76` or `0x77`; the program checks
  both.
- SDA is P1.6 and SCL is P1.7, with 3.3 V I2C pull-ups.
- The BoosterPack routes those I2C signals to the BME280.
- The LaunchPad P1.6 green-LED jumper is disconnected because P1.6 is used for
  I2C.
- The red LED is the LaunchPad's P1.0 LED. Connect an external green LED to
  P1.4 through a 220-330 ohm resistor, with its cathode to ground.

Check the BoosterPack schematic before powering it. Do not connect a 5 V I2C
pull-up to the MSP430.

## Build and run

1. In Code Composer Studio, create a new MSP430 project and select
   `MSP430G2231`.
2. Add `main.c` to the project and build it with the TI MSP430 compiler.
3. Connect the LaunchPad by USB, debug/program the device, and run it.

The source bit-bangs I2C and assumes the LaunchPad's default approximately
1 MHz clock. If the BoosterPack uses different SDA/SCL pins, change the
definitions at the top of `main.c`.

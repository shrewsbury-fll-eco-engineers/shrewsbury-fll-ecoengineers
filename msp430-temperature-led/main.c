#include <msp430.h>
#include <stdint.h>

#define BME280_ADDRESS_1   0x76u
#define BME280_ADDRESS_2   0x77u
#define BME280_REG_ID      0xD0u
#define BME280_REG_RESET   0xE0u
#define BME280_REG_STATUS  0xF3u
#define BME280_REG_CTRL_H  0xF2u
#define BME280_REG_CTRL_M  0xF4u
#define BME280_REG_TEMP    0xFAu
#define BME280_REG_CAL_T1  0x88u
#define BME280_ID          0x60u
#define BME280_MODE_FORCED 0x21u
#define BME280_LIMIT_C_X100 1500

#define I2C_SDA             BIT6
#define I2C_SCL             BIT7
#define RED_LED             BIT0
#define GREEN_LED           BIT4

static uint8_t bme280_address;
static uint16_t dig_t1;
static int16_t dig_t2;
static int16_t dig_t3;

static void i2c_delay(void)
{
    __delay_cycles(10);
}

static void sda_low(void)
{
    P1OUT &= (uint8_t)~I2C_SDA;
    P1DIR |= I2C_SDA;
}

static void sda_release(void)
{
    P1DIR &= (uint8_t)~I2C_SDA;
}

static void scl_low(void)
{
    P1OUT &= (uint8_t)~I2C_SCL;
    P1DIR |= I2C_SCL;
}

static uint8_t scl_release(void)
{
    uint16_t timeout = 1000u;

    P1DIR &= (uint8_t)~I2C_SCL;
    while ((P1IN & I2C_SCL) == 0u && timeout > 0u) {
        --timeout;
    }

    return (uint8_t)(timeout > 0u);
}

static uint8_t i2c_start(void)
{
    sda_release();
    if (!scl_release()) {
        return 0u;
    }
    i2c_delay();

    if ((P1IN & I2C_SDA) == 0u) {
        return 0u;
    }

    sda_low();
    i2c_delay();
    scl_low();
    return 1u;
}

static void i2c_stop(void)
{
    sda_low();
    i2c_delay();
    (void)scl_release();
    i2c_delay();
    sda_release();
    i2c_delay();
}

static uint8_t i2c_write_byte(uint8_t value)
{
    uint8_t bit;

    for (bit = 0u; bit < 8u; ++bit) {
        if ((value & 0x80u) != 0u) {
            sda_release();
        } else {
            sda_low();
        }

        i2c_delay();
        if (!scl_release()) {
            return 0u;
        }
        i2c_delay();
        scl_low();
        value <<= 1;
    }

    sda_release();
    i2c_delay();
    if (!scl_release()) {
        return 0u;
    }
    i2c_delay();

    bit = (uint8_t)((P1IN & I2C_SDA) == 0u);
    scl_low();
    return bit;
}

static uint8_t i2c_read_byte(uint8_t acknowledge, uint8_t *value)
{
    uint8_t bit;
    uint8_t result = 0u;

    sda_release();
    for (bit = 0u; bit < 8u; ++bit) {
        result <<= 1;
        if (!scl_release()) {
            return 0u;
        }
        i2c_delay();
        if ((P1IN & I2C_SDA) != 0u) {
            result |= 1u;
        }
        scl_low();
        i2c_delay();
    }

    if (acknowledge != 0u) {
        sda_low();
    } else {
        sda_release();
    }

    i2c_delay();
    if (!scl_release()) {
        return 0u;
    }
    i2c_delay();
    scl_low();
    sda_release();
    *value = result;
    return 1u;
}

static uint8_t bme280_read_registers(uint8_t reg, uint8_t *data,
                                    uint8_t length)
{
    uint8_t index;

    if (!i2c_start()) {
        return 0u;
    }
    if (!i2c_write_byte((uint8_t)(bme280_address << 1)) ||
        !i2c_write_byte(reg) ||
        !i2c_start() ||
        !i2c_write_byte((uint8_t)((bme280_address << 1) | 1u))) {
        i2c_stop();
        return 0u;
    }

    for (index = 0u; index < length; ++index) {
        if (!i2c_read_byte((uint8_t)(index + 1u < length),
                           &data[index])) {
            i2c_stop();
            return 0u;
        }
    }

    i2c_stop();
    return 1u;
}

static uint8_t bme280_write_register(uint8_t reg, uint8_t value)
{
    if (!i2c_start()) {
        return 0u;
    }

    if (!i2c_write_byte((uint8_t)(bme280_address << 1)) ||
        !i2c_write_byte(reg) ||
        !i2c_write_byte(value)) {
        i2c_stop();
        return 0u;
    }

    i2c_stop();
    return 1u;
}

static uint16_t read_u16_le(const uint8_t *data)
{
    return (uint16_t)((uint16_t)data[0] | ((uint16_t)data[1] << 8));
}

static int16_t read_i16_le(const uint8_t *data)
{
    uint16_t value = read_u16_le(data);

    if ((value & 0x8000u) != 0u) {
        return (int16_t)((int32_t)value - 65536L);
    }
    return (int16_t)value;
}

static uint8_t bme280_try_address(uint8_t address)
{
    uint8_t id;

    bme280_address = address;
    return (uint8_t)(bme280_read_registers(BME280_REG_ID, &id, 1u) &&
                     id == BME280_ID);
}

static uint8_t bme280_initialize(void)
{
    uint8_t calibration[6];

    if (!bme280_try_address(BME280_ADDRESS_1) &&
        !bme280_try_address(BME280_ADDRESS_2)) {
        return 0u;
    }

    if (!bme280_write_register(BME280_REG_RESET, 0xB6u)) {
        return 0u;
    }
    __delay_cycles(5000);

    if (!bme280_read_registers(BME280_REG_CAL_T1, calibration, 6u)) {
        return 0u;
    }

    dig_t1 = read_u16_le(&calibration[0]);
    dig_t2 = read_i16_le(&calibration[2]);
    dig_t3 = read_i16_le(&calibration[4]);
    if (dig_t1 == 0u) {
        return 0u;
    }

    return bme280_write_register(BME280_REG_CTRL_H, 0x01u);
}

static uint8_t bme280_read_temperature_c_x100(int32_t *temperature)
{
    uint8_t status;
    uint8_t data[3];
    uint8_t timeout;
    uint32_t adc_t;
    int32_t delta;
    int32_t var1;
    int32_t var2;
    int32_t t_fine;

    if (!bme280_write_register(BME280_REG_CTRL_M, BME280_MODE_FORCED)) {
        return 0u;
    }

    for (timeout = 0u; timeout < 50u; ++timeout) {
        __delay_cycles(1000);
        if (!bme280_read_registers(BME280_REG_STATUS, &status, 1u)) {
            return 0u;
        }
        if ((status & 0x08u) == 0u) {
            break;
        }
    }
    if (timeout == 50u ||
        !bme280_read_registers(BME280_REG_TEMP, data, 3u)) {
        return 0u;
    }

    adc_t = ((uint32_t)data[0] << 12) |
            ((uint32_t)data[1] << 4) |
            ((uint32_t)data[2] >> 4);

    delta = (int32_t)(adc_t >> 4) - (int32_t)dig_t1;
    var1 = ((((int32_t)(adc_t >> 3) - ((int32_t)dig_t1 << 1)) *
             (int32_t)dig_t2) >> 11);
    var2 = (((delta * delta) >> 12) * (int32_t)dig_t3) >> 14;
    t_fine = var1 + var2;
    *temperature = (t_fine * 5 + 128) >> 8;
    return 1u;
}

static void set_leds(uint8_t red_on)
{
    P1OUT &= (uint8_t)~(RED_LED | GREEN_LED);
    P1OUT |= (red_on != 0u) ? RED_LED : GREEN_LED;
}

int main(void)
{
    int32_t temperature_c_x100;

    WDTCTL = WDTPW | WDTHOLD;
    P1OUT = 0u;
    P1DIR = (uint8_t)((P1DIR & (uint8_t)~(I2C_SDA | I2C_SCL)) |
                      RED_LED | GREEN_LED);

    if (!bme280_initialize()) {
        set_leds(1u);
        for (;;) {
        }
    }

    for (;;) {
        if (!bme280_read_temperature_c_x100(&temperature_c_x100)) {
            set_leds(1u);
        } else {
            set_leds((uint8_t)(temperature_c_x100 > BME280_LIMIT_C_X100));
        }
        __delay_cycles(1000000);
    }
}

import time

import gpiozero
import RPi.GPIO as gpio
from neopixel import Adafruit_NeoPixel

# LEDs. PWMLED is drop-in compatible with LED for on()/off() (on() sets
# value=1.0), so existing callers are unaffected; the only addition is the
# ability to set a brightness via .value. Uses the default gpiozero pin
# factory (RPiGPIOFactory on this board, plain software PWM) - not pigpio, so
# there is no DMA channel to collide with the mane's rpi_ws281x driver.
# Measured on a Pi 1 B+: running both PWM-dimmed eyes alongside a continuously
# rendering mane costs roughly 25-30% CPU for the process (was near 0% with
# plain LED), no jitter or exceptions across hundreds of renders.
left_eye = gpiozero.PWMLED(17)
right_eye = gpiozero.PWMLED(27)

# Button
button = gpiozero.Button(23)


# LED strip configuration:
LED_COUNT      = 9      # Number of LED pixels.
LED_PIN        = 18      # GPIO pin connected to the pixels (must support PWM!).
LED_FREQ_HZ    = 800000  # LED signal frequency in hertz (usually 800khz)
LED_DMA        = 5       # DMA channel to use for generating signal (try 5)
LED_BRIGHTNESS = 128     # Set to 0 for darkest and 255 for brightest
LED_CHANNEL    = 0       # PWM channel
LED_INVERT     = False   # True to invert the signal (when using NPN transistor level shift)

ws2812 = Adafruit_NeoPixel(LED_COUNT, LED_PIN, LED_FREQ_HZ, LED_DMA, LED_INVERT, LED_BRIGHTNESS, LED_CHANNEL)
ws2812.begin()

# LEDs


def leftEyeOn():
    left_eye.on()


def leftEyeOff():
    left_eye.off()


def rightEyeOn():
    right_eye.on()


def rightEyeOff():
    right_eye.off()


def leftEyeBrightness(value):
    """Set the left eye's brightness. value: 0.0 (off) to 1.0 (full on)."""
    left_eye.value = value


def rightEyeBrightness(value):
    """Set the right eye's brightness. value: 0.0 (off) to 1.0 (full on)."""
    right_eye.value = value


def getLeftEyeBrightness():
    return left_eye.value


def getRightEyeBrightness():
    return right_eye.value

# Button


def buttonPressed():
    # is_pressed is a gpiozero property, not a method.
    return button.is_pressed  # nosemgrep


# Nose
# Upper bound for a nose() reading. The sensor charges a capacitor and times how
# long the pin takes to go high, so darker means longer - and in a dark room the
# pin may never flip at all. Without a cap the loop below would spin forever, and
# because callers funnel all hardware access through a single worker thread (see
# the http-api project), one stuck reading takes down every other endpoint too,
# not just this one. Room light measures ~0.3 s, so 2 s is well clear of normal.
NOSE_TIMEOUT = 2.0


def measure(pin, timeout=NOSE_TIMEOUT):
    """Charge time of the sensor on *pin*, in seconds.

    Returns *timeout* if the pin does not go high in time - that is not a real
    reading but a floor value meaning "at least this dark". A float is always
    returned so that callers comparing against a threshold keep working.
    """
    startTime = time.time()
    gpio.setup(pin, gpio.OUT)
    gpio.output(pin, gpio.LOW)
    time.sleep(0.1)
    gpio.setup(pin, gpio.IN)
    while gpio.input(pin) == 0:
        if time.time() - startTime > timeout:
            return timeout
        # Yield the CPU between polls. A tight `pass` loop spins a full core
        # for the whole charge time (~0.3s), which on a single-core Pi is a
        # ~30% permanent load when /nose is polled once a second. Sleeping 1ms
        # cuts CPU ~3x and does not affect the reading: the charge time is
        # three orders of magnitude larger than the poll interval.
        time.sleep(0.001)
    return time.time() - startTime


def nose():
    return measure(22)


def brightness(b=0.2):
    """Set the display brightness between 0.0 and 1.0

    0.2 is highly recommended, UnicornHat can get painfully bright!

    :param b: Brightness from 0.0 to 1.0 (default 0.2)
    """

    if b > 1 or b < 0:
        raise ValueError('Brightness must be between 0.0 and 1.0')

    # Absolute max brightness has been capped to 50%, do not change
    # this unless you know what you're doing.
    # UnicornHAT draws too much current above 50%.
    level = int(b*128.0)
    if level < 30:
        print("Warning: Low brightness chosen, your UnicornHAT might not light up!")
    ws2812.setBrightness(level)


def getBrightness():
    """Get the display brightness value

    Returns a float between 0.0 and 1.0
    """
    return round(ws2812.getBrightness()/128.0, 3)


def clear():
    """Clear the buffer"""
    for x in range(LED_COUNT):
        setPixel(x, 0, 0, 0)
    show()


def off():
    """Clear the buffer and immediately update UnicornShield
    Turns off all pixels."""
    clear()
    show()


def setPixel(x, r, g, b):
    """Set a single pixel to RGB colour

    :param x: Number of LED from 0 to 9

    """
    # Because of wrong numbering
    positons = [0,1,2,3,4,5,6,7,8]
    ws2812.setPixelColorRGB(positons[x], r, g, b)


def getPixel(x ):
    """Get the RGB value of a single pixel
    """

    pixel = ws2812.getPixelColorRGB(x)
    return int(pixel.r), int(pixel.g), int(pixel.b)


def setAll(r, g, b):
    """Set all pixels to a specific colour"""
    for x in range(LED_COUNT):
        setPixel(x,r,g,b)


def show():
    """Update UnicornHat with the contents of the display buffer"""
    ws2812.show()

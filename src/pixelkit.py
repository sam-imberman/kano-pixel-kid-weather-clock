# Minimal hardware layer for the Kano Pixel Kit (ESP32).
# Pin map from murilopolese/kano-pixel-kit-pixel32.

import time
from machine import Pin, ADC
from neopixel import NeoPixel

WIDTH = 16
HEIGHT = 8
MAX_BRIGHTNESS = 0.5  # hard cap: protects the power supply and little eyes

_np = NeoPixel(Pin(4, Pin.OUT), WIDTH * HEIGHT)
_buf = [(0, 0, 0)] * (WIDTH * HEIGHT)
_brightness = 0.2


def set_brightness(b):
    global _brightness
    _brightness = max(0.0, min(MAX_BRIGHTNESS, b))


def clear():
    for i in range(WIDTH * HEIGHT):
        _buf[i] = (0, 0, 0)


def set(x, y, rgb):
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        _buf[y * WIDTH + x] = rgb


def get(x, y):
    return _buf[y * WIDTH + x]


def show():
    b = _brightness
    for i in range(WIDTH * HEIGHT):
        r, g, bl = _buf[i]
        r = int(r * b)
        g = int(g * b)
        bl = int(bl * b)
        # Keep very dim-but-nonzero channels visible at night brightness.
        if r == 0 and _buf[i][0] > 0:
            r = 1
        if g == 0 and _buf[i][1] > 0:
            g = 1
        if bl == 0 and _buf[i][2] > 0:
            bl = 1
        _np[i] = (r, g, bl)
    _np.write()


# --- Dial ------------------------------------------------------------------

_dial = ADC(Pin(36))
_dial.atten(ADC.ATTN_11DB)


def dial():
    """0..4095"""
    return _dial.read()


# --- Buttons / joystick (digital, active low) -------------------------------

_PINS = {
    "up": 35,
    "down": 34,
    "left": 26,
    "right": 25,
    "click": 27,
    "a": 23,
    "b": 18,
}

REPEAT_DELAY = 400  # ms before auto-repeat starts
REPEAT_RATE = 70  # ms between repeats


class _Button:
    def __init__(self, gpio):
        # GPIO 34-39 are input-only with no internal pull resistors.
        pull = None if gpio >= 34 else Pin.PULL_UP
        self.pin = Pin(gpio, Pin.IN, pull) if pull else Pin(gpio, Pin.IN)
        self.down_since = None
        self.next_repeat = 0
        self.fired = False

    def update(self, now):
        self.fired = False
        if self.pin.value() == 0:
            if self.down_since is None:
                self.down_since = now
                self.next_repeat = time.ticks_add(now, REPEAT_DELAY)
                self.fired = True
            elif time.ticks_diff(now, self.next_repeat) >= 0:
                self.next_repeat = time.ticks_add(now, REPEAT_RATE)
                self.fired = True
        else:
            self.down_since = None


buttons = {name: _Button(gpio) for name, gpio in _PINS.items()}


def poll():
    """Call once per frame."""
    now = time.ticks_ms()
    for b in buttons.values():
        b.update(now)


def pressed(name):
    """True on the frame a button goes down, and repeatedly while held."""
    return buttons[name].fired


def held(name):
    return buttons[name].down_since is not None

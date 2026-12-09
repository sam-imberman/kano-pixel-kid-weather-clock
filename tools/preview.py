"""Render the Pixel Kit screens in the terminal (no hardware needed).

    python3 tools/preview.py

Fakes the MicroPython-only modules so src/ can be imported under CPython,
then prints a few frames and runs some logic checks.
"""
import calendar
import json
import os
import random  # noqa: F401  (import before swapping in the fake time module)
import sys
import time as _t
import types

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, SRC)

# --- fakes ---------------------------------------------------------------

FAKE_NOW = [0]  # UTC seconds since 1970


def _mod(name, **attrs):
    m = types.ModuleType(name)
    m.__dict__.update(attrs)
    sys.modules[name] = m
    return m


class Pin:
    IN, OUT, PULL_UP = 1, 2, 3

    def __init__(self, *a, **k):
        pass

    def value(self):
        return 1  # not pressed


class ADC:
    ATTN_11DB = 3

    def __init__(self, *a):
        pass

    def atten(self, *a):
        pass

    def read(self):
        return 0


class NeoPixel:
    def __init__(self, pin, n):
        self.px = [(0, 0, 0)] * n

    def __setitem__(self, i, v):
        self.px[i] = v

    def write(self):
        pass


class WLAN:
    def __init__(self, *a):
        pass

    def active(self, *a):
        pass

    def isconnected(self):
        return True

    def connect(self, *a):
        pass


_mod("machine", Pin=Pin, ADC=ADC)
_mod("neopixel", NeoPixel=NeoPixel)
_mod("network", WLAN=WLAN, STA_IF=0)
_mod("ntptime", settime=lambda: None)
_mod("requests", get=None)
if not os.path.exists(os.path.join(SRC, "config.py")):
    import importlib.util

    spec = importlib.util.spec_from_file_location("config", os.path.join(SRC, "config.example.py"))
    cfg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cfg)
    sys.modules["config"] = cfg

# MicroPython-flavoured time: 8-tuples, mktime is UTC.
_mod(
    "time",
    time=lambda: FAKE_NOW[0],
    gmtime=lambda s: tuple(_t.gmtime(s))[:8],
    mktime=lambda tt: calendar.timegm(tuple(tt[:6]) + (0, 0, 0)),
    ticks_ms=lambda: int(_t.monotonic() * 1000),
    ticks_diff=lambda a, b: a - b,
    ticks_add=lambda a, b: a + b,
    sleep_ms=lambda ms: None,
)

import pixelkit as pk  # noqa: E402
import modes  # noqa: E402
import timekeep  # noqa: E402
import config  # noqa: E402

# Pull bedtime_phase out of main.py without running main().
_main_src = open(os.path.join(SRC, "main.py")).read().replace("\nmain()\n", "\n")
_main = types.ModuleType("main_preview")
exec(compile(_main_src, "main.py", "exec"), _main.__dict__)


def render(title):
    print(title)
    for y in range(pk.HEIGHT):
        line = ""
        for x in range(pk.WIDTH):
            r, g, b = pk.get(x, y)
            if (r, g, b) == (0, 0, 0):
                line += "\x1b[48;2;20;20;20m  "
            else:
                line += "\x1b[48;2;%d;%d;%dm  " % (r, g, b)
        print(line + "\x1b[0m")
    print()


# --- screens ---------------------------------------------------------------

clock = modes.Clock()
clock.sat = 0.8
clock.hue = 30
pk.clear()
clock.draw((2026, 12, 8, 19, 42, 10, 1, 342), 0)
render("Clock 19:42")

wx = types.SimpleNamespace(temperature=None, code=None, is_day=True)
for temp, code, day in [(-27, 0, False), (-20, 71, True), (-9.6, 3, True), (-4, 0, False),
                        (0, 45, True), (4, 61, True), (9.6, 2, True), (18, 0, True),
                        (24.2, 61, True), (31, 95, True), (None, None, True)]:
    wx.temperature, wx.code, wx.is_day = temp, code, day
    pk.clear()
    modes.draw_weather(wx, 0)
    render("Weather %s C, code %s, %s" % (temp, code, "day" if day else "night"))

pk.clear()
modes.draw_moon(0)
render("Bedtime moon")

# --- logic checks ------------------------------------------------------------


def utc(y, mo, d, h, mi=0):
    return calendar.timegm((y, mo, d, h, mi, 0, 0, 0, 0))


checks = [
    (timekeep.utc_offset_hours(utc(2026, 1, 15, 12)), -5),
    (timekeep.utc_offset_hours(utc(2026, 7, 1, 12)), -4),
    (timekeep.utc_offset_hours(utc(2026, 3, 8, 6, 59)), -5),  # DST starts 2026-03-08 07:00Z
    (timekeep.utc_offset_hours(utc(2026, 3, 8, 7, 0)), -4),
    (timekeep.utc_offset_hours(utc(2026, 11, 1, 5, 59)), -4),  # ends 2026-11-01 06:00Z
    (timekeep.utc_offset_hours(utc(2026, 11, 1, 6, 0)), -5),
]
config.BEDTIME, config.WAKE_TIME, config.MOON_MINUTES = (19, 30), (7, 0), 5
for hm, want in [((19, 29), "day"), ((19, 30), "moon"), ((19, 34), "moon"), ((19, 35), "night"),
                 ((23, 59), "night"), ((0, 0), "night"), ((6, 59), "night"), ((7, 0), "day"),
                 ((12, 0), "day")]:
    checks.append((_main.bedtime_phase((2026, 1, 1, hm[0], hm[1], 0, 0, 0)), want))

FAKE_NOW[0] = utc(2026, 12, 8, 23, 50)
checks.append((timekeep.localtime()[3:5], (18, 50)))

bad = [(got, want) for got, want in checks if got != want]
print("logic checks: %d/%d ok" % (len(checks) - len(bad), len(checks)))
for got, want in bad:
    print("  FAIL: got", got, "want", want)
sys.exit(1 if bad else 0)
